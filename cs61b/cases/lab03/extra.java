import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import intlist.IntList;
import sllist.SLList;
class MoChecks {
    @Test void q1_连续匹配() {
        var a = IntList.of(-1,-1,3,-1);
        IntList.replaceID(a,-1,0);
        assertEquals(IntList.of(0,0,3,0),a);
    }
    @Test void q1_返回完整副本() {
        var a = IntList.of(3,2,3,4);
        var b = IntList.replaceRND(a,3,0);
        assertEquals(IntList.of(0,2,0,4),b);
        assertEquals(IntList.of(3,2,3,4),a);
        assertNotSame(a,b);
    }
    @Test void q1_递归保留尾节点() {
        var a = IntList.of(4,4);
        var tail = a.rest;
        IntList.replaceRD(a,4,1);
        assertSame(tail,a.rest);
        assertEquals(IntList.of(1,1),a);
    }
    @Test void q2_连续插入() {
        var l = new SLList();
        l.insert(3,20); l.insert(1,0); l.insert(2,1);
        assertArrayEquals(new int[]{1,2,3},l.toArray());
    }
    @Test void q3_先降后升() {
        var a = IntList.of(1,-2,0);
        assertSame(a,a.stairify());
        assertEquals(IntList.of(1,0,-1,-2,-1,0), a);
    }
}
