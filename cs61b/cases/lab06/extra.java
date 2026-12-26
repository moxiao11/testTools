import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_等大时方向正确() {
        var u = new UnionFind(4);
        u.union(0,1); u.union(2,3); u.union(1,2);
        assertEquals(3,u.find(0));
        assertEquals(3,u.parent(0));
        assertEquals(-4,u.parent(3));
    }
    @Test void q1_重复合并大小不变() {
        var u = new UnionFind(3);
        u.union(0,1); u.union(1,0); u.union(1,1);
        assertEquals(2,u.sizeOf(0));
        assertFalse(u.connected(0,2));
    }
    @Test void q1_越界() {
        var u = new UnionFind(3);
        assertThrows(IllegalArgumentException.class, () -> u.find(-1));
        assertThrows(IllegalArgumentException.class, () -> u.union(2,3));
    }
    @Test void q1_较小的树挂到大树() {
        var u = new UnionFind(8);
        for(int i=1;i<8;i++) u.union(0,i);
        for(int i=0;i<8;i++) assertEquals(1,u.find(i));
        assertEquals(8,u.sizeOf(7));
    }
}
