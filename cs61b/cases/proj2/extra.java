import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_快照独立() {
        var a = new ArrayDeque61B<Integer>();
        a.addLast(3);
        var copy = a.toList();
        a.addFirst(8);
        assertEquals(List.of(3),copy);
    }
    @Test void q1_清空后反复扩容() {
        var a = new ArrayDeque61B<Integer>();
        for (int round=0;round<3;round++) {
            for(int i=0;i<512;i++) a.addFirst(i);
            for(int i=0;i<512;i++) assertEquals(i,a.removeLast());
            assertTrue(a.isEmpty());
        }
    }
    @Test void q1_混合操作与标准库对照() {
        var a = new ArrayDeque61B<Integer>();
        var b = new ArrayDeque<Integer>();
        var r = new Random(2026);
        for(int i=0;i<1500;i++) {
            switch (r.nextInt(4)) {
                case 0 -> { a.addFirst(i); b.addFirst(i); }
                case 1 -> { a.addLast(i); b.addLast(i); }
                case 2 -> assertEquals(b.pollFirst(),a.removeFirst());
                default -> assertEquals(b.pollLast(),a.removeLast());
            }
            assertEquals(b.size(),a.size());
            assertEquals(new ArrayList<>(b),a.toList(),"step="+i);
        }
    }
    @Test void q2_空队列文本() {
        assertEquals("[]",new ArrayDeque61B<String>().toString());
    }
    @Test void q2_逻辑顺序相同而底层位置不同() {
        var a = new ArrayDeque61B<Integer>();
        var b = new ArrayDeque61B<Integer>();
        for(int i=0;i<100;i++) { a.addFirst(99-i); b.addLast(i); }
        assertEquals(a,b);
        assertEquals(b,a);
        assertEquals(b.toList().toString(),a.toString());
    }
}
