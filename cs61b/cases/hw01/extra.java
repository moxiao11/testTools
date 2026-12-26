import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_零乘负数() { assertEquals(0, Arithmetic.product(-17, 0)); }
    @Test void q1_异号() { assertEquals(-12, Arithmetic.product(3, -4)); }
    @Test void q1_加法单位元() { assertEquals(-19, Arithmetic.sum(-19, 0)); }
    @Test void q1_加法抵消() { assertEquals(0, Arithmetic.sum(155, -155)); }
    @Test void q1_负数相加() { assertEquals(-37, Arithmetic.sum(-20, -17)); }
    @Test void q1_整数边界() { assertEquals(Integer.MAX_VALUE, Arithmetic.sum(Integer.MAX_VALUE - 1, 1)); }
}
