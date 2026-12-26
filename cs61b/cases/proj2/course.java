import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_空队列() {
        var a = new ArrayDeque61B<Integer>();
        assertTrue(a.isEmpty());
        assertNull(a.getFirst()); assertNull(a.getLast());
        assertNull(a.removeFirst()); assertNull(a.removeLast());
        assertEquals(0,a.size());
    }
    @Test void q1_首尾交错() {
        var a = new ArrayDeque61B<String>();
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
        var a = new ArrayDeque61B<Integer>();
        a.addLast(1);
        assertNull(a.get(-1)); assertNull(a.get(1));
    }
    @Test void q2_字符串与相等性() {
        var a = new ArrayDeque61B<Integer>();
        var b = new ArrayDeque61B<Integer>();
        a.addFirst(1); a.addLast(2);
        b.addLast(1); b.addLast(2);
        assertEquals("[1, 2]",a.toString());
        assertEquals(a,b);
        assertNotEquals(a,null);
        b.removeLast();
        assertNotEquals(a,b);
    }
    @Test void q2_遍历顺序() {
        Iterable<?> a = (Iterable<?>) (Object) pair();
        var items = new ArrayList<>();
        for (Object x : a) items.add(x);
        assertEquals(List.of(1,2),items);
    }
    private ArrayDeque61B<Integer> pair() {
        var a = new ArrayDeque61B<Integer>();
        a.addFirst(1); a.addLast(2);
        return a;
    }
}
