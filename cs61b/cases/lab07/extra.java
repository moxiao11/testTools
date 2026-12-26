import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import timing.AList;
class MoChecks {
    @Test void q2_不再每次只扩一个位置() throws ReflectiveOperationException {
        var l = new AList<Integer>();
        var items = AList.class.getDeclaredField("items");
        items.setAccessible(true);
        int previous = ((Object[])items.get(l)).length;
        int largestGrowth = 0;
        for (int i=0;i<1024;i++) {
            l.addLast(i);
            int length = ((Object[])items.get(l)).length;
            largestGrowth = Math.max(largestGrowth, length - previous);
            previous = length;
        }
        assertTrue(largestGrowth > 1, "扩容时至少应有一次增长超过一个位置");
    }
    @Test void q2_扩容后保持顺序() {
        var l = new AList<Integer>();
        for (int i=0;i<4096;i++) l.addLast(i);
        for (int i=0;i<4096;i++) assertEquals(i, l.get(i));
    }
    @Test void q2_移除后再添加() {
        var l = new AList<String>();
        for (int i=0;i<128;i++) l.addLast("k"+i);
        for (int i=127;i>=0;i--) assertEquals("k"+i, l.removeLast());
        l.addLast("last");
        assertEquals("last",l.getLast());
        assertEquals(1,l.size());
    }
}
