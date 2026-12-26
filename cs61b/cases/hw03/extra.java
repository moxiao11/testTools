import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_节点身份不变() {
        IntList last = new IntList(0, null), first = new IntList(2, last);
        assertSame(first, IntList.incrRecursiveDestructive(first, -2));
        assertSame(last, first.rest);
        assertEquals(0, first.first);
        assertEquals(-2, last.first);
        assertNull(last.rest);
    }
    @Test void q1_单节点() {
        IntList x = new IntList(-7, null);
        assertSame(x, IntList.incrRecursiveDestructive(x, 8));
        assertEquals(1, x.first);
    }
    @Test void q1_增量为零() {
        IntList x = new IntList(3, null);
        assertSame(x, IntList.incrRecursiveDestructive(x, 0));
        assertEquals(3, x.first);
    }
}
