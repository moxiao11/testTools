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
    @Test void q1_重复调用没有状态残留() {
        for (int i = 0; i < 2; i++) assertEquals("    *\n   **\n  ***\n ****\n*****", printed(StarTriangle5::starTriangle5));
    }
    @Test void q2_一行() { assertEquals("*", printed(() -> StarTriangleN.starTriangle(1))); }
    @Test void q2_十五行逐行检查() {
        String[] lines = printed(() -> StarTriangleN.starTriangle(15)).split("\n", -1);
        assertEquals(15, lines.length);
        for (int i = 1; i <= 15; i++) assertEquals(" ".repeat(15-i)+"*".repeat(i), lines[i-1]);
    }
    @Test void q3_空字符串() { assertEquals("", printed(() -> PrintIndexed.printIndexed(""))); }
    @Test void q3_两位数下标() { assertEquals("a10b9c8d7e6f5g4h3i2j1k0", printed(() -> PrintIndexed.printIndexed("abcdefghijk"))); }
    @Test void q3_空格与符号() { assertEquals("A2 1!0", printed(() -> PrintIndexed.printIndexed("A !"))); }
    @Test void q4_空串() { assertEquals("", DoubleUp.doubleUp("")); }
    @Test void q4_数字和空格() { assertEquals("11  33", DoubleUp.doubleUp("1 3")); }
    @Test void q4_不向终端输出() { assertEquals("", printed(() -> assertEquals("##", DoubleUp.doubleUp("#")))); }
}
