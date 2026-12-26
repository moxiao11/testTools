import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import syntaxexercises.*;
class MoChecks {
    @Test void q1_相同重量() {
        var a = new Cat("a", 5);
        var b = new Cat("b", 5);
        assertFalse(a.isHeavierThan(b));
        assertEquals(10, Cat.totalWeight(a, b));
    }
    @Test void q1_两只猫互换() {
        var a = new Cat("a", 3);
        var b = new Cat("b", 10);
        assertTrue(b.isHeavierThan(a));
        assertFalse(a.isHeavierThan(b));
    }
    @Test void q2_负偶数与重复项() {
        var a = new ArrayList<>(List.of(-4, 0, 3, 2, 2));
        assertEquals(List.of(-4,0,2,2), ListExercises.evens(a));
        assertEquals(List.of(-4,0,3,2,2), a);
    }
    @Test void q2_原地更新() {
        var a = new LinkedList<>(List.of(-1,0,4));
        ListExercises.doubleAll(a);
        assertEquals(List.of(-2,0,8),a);
    }
    @Test void q3_大小写分开() {
        assertEquals(Map.of("Ab",2,"ab",1), MapExercises.countWords(List.of("Ab","ab","Ab")));
    }
    @Test void q3_重复调用互不影响() {
        MapExercises.countWords(List.of("a"));
        assertEquals(Map.of("b",1),MapExercises.countWords(List.of("b")));
    }
}
