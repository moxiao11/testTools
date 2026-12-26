import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_空队列() {
        var a = new LinkedListDeque61B<Integer>();
        assertTrue(a.isEmpty());
        assertNull(a.getFirst()); assertNull(a.getLast());
        assertNull(a.removeFirst()); assertNull(a.removeLast());
        assertEquals(0,a.size());
    }
    @Test void q1_首尾交错() {
        var a = new LinkedListDeque61B<String>();
        a.addFirst("a"); a.addLast("b"); a.addFirst("c");
        assertEquals("c",a.getFirst());
        assertEquals("b",a.getLast());
        assertEquals(List.of("c","a","b"),a.toList());
        assertEquals("b",a.removeLast());
        assertEquals("c",a.removeFirst());
        assertEquals(1,a.size());
        assertEquals("a",a.get(0));
    }
    @Test void q1_超出范围() {
        var a = new LinkedListDeque61B<Integer>();
        a.addLast(1);
        assertNull(a.get(-1)); assertNull(a.get(1));
    }
    @Test void q2_递归边界() {
        var a = new LinkedListDeque61B<Integer>();
        assertNull(a.getRecursive(0));
        a.addLast(8); a.addFirst(7);
        assertNull(a.getRecursive(-1)); assertNull(a.getRecursive(2));
        assertEquals(8,a.getRecursive(1));
    }
}
