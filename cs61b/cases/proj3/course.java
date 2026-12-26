import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q2_拒绝非法网格() {
        assertThrows(IllegalArgumentException.class, () -> new Percolation(0));
        var p = new Percolation(2);
        assertThrows(IndexOutOfBoundsException.class, () -> p.open(-1,0));
        assertThrows(IndexOutOfBoundsException.class, () -> p.isFull(1,2));
    }
    @Test void q2_底边孤点不会回流() {
        var p = new Percolation(3);
        for(int i=0;i<3;i++) p.open(i,0);
        p.open(2,2);
        assertTrue(p.percolates());
        assertFalse(p.isFull(2,2));
    }
}
