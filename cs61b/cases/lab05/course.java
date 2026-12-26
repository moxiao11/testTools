import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @SuppressWarnings("unchecked")
    private int compare(Star a, Star b) {
        return ((Comparable<Star>)(Object)a).compareTo(b);
    }
    @Test void q1_按质量比较() {
        var a = new Star("a",2,1,6);
        var b = new Star("b",1,2,3);
        assertTrue(compare(a,b)<0);
        assertTrue(compare(b,a)>0);
    }
    @Test void q1_同质量() {
        assertEquals(0, compare(new Star("a",2,1,6),new Star("b",3,1,4)));
    }
}
