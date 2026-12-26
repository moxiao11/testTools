import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import java.io.*;
class MoChecks {
    private String printed(Runnable action) {
        var original = System.out;
        var buffer = new ByteArrayOutputStream();
        try (var stream = new PrintStream(buffer)) {
            System.setOut(stream);
            action.run();
        } finally {
            System.setOut(original);
        }
        return buffer.toString().replace("\r\n", "\n").replaceFirst("\n\\z", "");
    }
    @Test void q1_右对齐() {
        assertEquals("    *\n   **\n  ***\n ****\n*****", printed(StarTriangle5::starTriangle5));
    }
    @Test void q2_六行() {
        assertEquals("     *\n    **\n   ***\n  ****\n *****\n******", printed(() -> StarTriangleN.starTriangle(6)));
    }
    @Test void q3_英文单词() { assertEquals("l3e2a1f0", printed(() -> PrintIndexed.printIndexed("leaf"))); }
    @Test void q4_返回新字符串() { assertEquals("bbooookk", DoubleUp.doubleUp("book")); }
}
