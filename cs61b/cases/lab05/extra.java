import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @SuppressWarnings("unchecked")
    private int compare(Star a, Star b) {
        return ((Comparable<Star>)(Object)a).compareTo(b);
    }
    @Test void q1_接近的小数质量() {
        assertTrue(compare(new Star("a",1,1.25,3),new Star("b",2,1.2,4))>0);
    }
    @Test void q2_字符在首尾重复() {
        assertTrue(WordComparators.getCharComparator('f').compare("fox f","fox")>0);
    }
    @Test void q2_元音并列() {
        assertEquals(0,WordComparators.getCharListComparator(List.of('a','e')).compare("aee","aaa"));
    }
    @Test void q3_并列保留首次出现() {
        assertEquals("bat",WordFinder.findMax(new String[]{"m","bat","cat"},Comparator.comparingInt(String::length)));
    }
}
