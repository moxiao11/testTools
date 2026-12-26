import java.nio.file.*;
import java.util.*;
import org.junit.platform.engine.TestExecutionResult;
import org.junit.platform.engine.support.descriptor.MethodSource;
import org.junit.platform.engine.support.descriptor.ClassSource;
import org.junit.platform.launcher.*;
import org.junit.platform.launcher.core.*;
import static org.junit.platform.engine.discovery.DiscoverySelectors.selectMethod;

/** One manifest entry = one completed test method. JUnit Vintage handles JUnit 4. */
public class Runner implements TestExecutionListener {
    private final Map<String, Boolean> results = new HashMap<>();
    private boolean incomplete;

    public void executionSkipped(TestIdentifier id, String reason) {
        incomplete = true;
    }

    public void executionFinished(TestIdentifier id, TestExecutionResult result) {
        var status = result.getStatus();
        if (!id.isTest()) {
            if (status != TestExecutionResult.Status.SUCCESSFUL) incomplete = true;
            return;
        }
        if (status == TestExecutionResult.Status.ABORTED) incomplete = true;
        // Vintage reports an overloaded test (HW07 sanityKeySetTest) as a ClassSource.
        var source = id.getSource().orElseThrow();
        String key;
        if (source instanceof MethodSource method) {
            key = method.getClassName() + "#" + method.getMethodName();
        } else if (source instanceof ClassSource cls) {
            key = cls.getClassName() + "#" + id.getLegacyReportingName();
        } else {
            throw new IllegalArgumentException("测试来源不明确：" + source);
        }
        if (results.put(key, status == TestExecutionResult.Status.SUCCESSFUL) != null) incomplete = true;
        result.getThrowable().ifPresent(t -> {
            if (t instanceof LinkageError || t instanceof VirtualMachineError) incomplete = true;
            System.err.println(key + "  " + t);
            if (Boolean.getBoolean("verbose")) t.printStackTrace();
        });
    }

    public static void main(String[] args) throws Exception {
        var request = LauncherDiscoveryRequestBuilder.request();
        var tests = Arrays.asList(args).subList(1, args.length);
        tests.forEach(t -> request.selectors(selectMethod(t)));
        var listener = new Runner();
        LauncherFactory.create().execute(request.build(), listener);
        if (listener.incomplete || !listener.results.keySet().equals(new HashSet<>(tests))) {
            throw new IllegalStateException("未完整执行指定的 JUnit 方法："+listener.results.keySet()+"，要求："+tests);
        }
        var lines = tests.stream().map(t -> t + "\t" + listener.results.get(t)).toList();
        Files.write(Path.of(args[0]), lines, StandardOpenOption.CREATE_NEW);
    }
}
