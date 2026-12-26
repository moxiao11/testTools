import java.util.*;
import org.junit.platform.launcher.core.*;
import org.junit.platform.launcher.listeners.SummaryGeneratingListener;
import static org.junit.platform.engine.discovery.DiscoverySelectors.selectClass;

/** Project 1A only. Use a JDK collection as a test double, never compile the student's 1B. */
class LinkedListDeque61B<T> extends LinkedList<T> implements Deque61B<T> {
    static String fault = "";
    public void addLast(T value) {
        if (fault.equals("addLast")) super.addFirst(value);
        else super.addLast(value);
    }
    public T get(int i) {
        if (i < 0 || i >= size()) return fault.equals("bounds") ? super.get(i) : null;
        return super.get(i);
    }
    public T getRecursive(int i) { return fault.equals("recursive") ? null : get(i); }
    public T getFirst() { return peekFirst(); }
    public T getLast() { return peekLast(); }
    public T removeFirst() { return isEmpty() ? null : super.removeFirst(); }
    public T removeLast() {
        if (fault.equals("remove")) return removeFirst();
        return isEmpty() ? null : super.removeLast();
    }
    public List<T> toList() { return new ArrayList<>(this); }
}
class Probe {
    static long failures(String mode) {
        LinkedListDeque61B.fault = mode;
        var request = LauncherDiscoveryRequestBuilder.request()
                .selectors(selectClass(LinkedListDeque61BTest.class)).build();
        var summary = new SummaryGeneratingListener();
        LauncherFactory.create().execute(request, summary);
        var s = summary.getSummary();
        if (s.getTestsStartedCount() == 0 || s.getTestsAbortedCount() != 0 || s.getTestsSkippedCount() != 0
                || s.getContainersFailedCount() != 0) throw new IllegalStateException("测试不完整");
        return s.getTestsFailedCount();
    }
    static void detects(String mode) {
        org.junit.jupiter.api.Assertions.assertEquals(0, failures(""), "正确的队列也没有通过你的测试");
        org.junit.jupiter.api.Assertions.assertTrue(failures(mode) > 0, "测试没发现错误：" + mode);
    }
}
