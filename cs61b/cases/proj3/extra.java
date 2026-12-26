import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_重复开放只数一次() {
        var p = new Percolation(3);
        for(int i=0;i<10;i++) p.open(0,2);
        assertEquals(1,p.numberOfOpenSites());
        assertTrue(p.isFull(0,2));
        assertFalse(p.percolates());
    }
    @Test void q1_对角线不算连通() {
        var p = new Percolation(4);
        for(int i=0;i<4;i++) p.open(i,i);
        assertFalse(p.percolates());
        assertFalse(p.isFull(3,3));
    }
    @Test void q2_先开底边后连通() {
        var p = new Percolation(4);
        p.open(3,0);
        for(int i=3;i>=0;i--) p.open(i,3);
        assertFalse(p.isFull(3,0));
        p.open(3,1); p.open(3,2);
        assertTrue(p.isFull(3,0));
    }
    @Test void q2_越界访问不改计数() {
        var p = new Percolation(1);
        assertThrows(IndexOutOfBoundsException.class, () -> p.isOpen(1,0));
        assertThrows(IndexOutOfBoundsException.class, () -> p.open(0,-1));
        assertEquals(0,p.numberOfOpenSites());
    }
}
