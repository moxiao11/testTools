import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import main.*;
class MoChecks {
    private NGramMap data() {
        return new NGramMap("mograde/words.txt","mograde/years.txt");
    }
    @Test void q2_完整次数() {
        assertEquals(Map.of(2000,3.0,2001,9.0),data().countHistory("apple"));
    }
    @Test void q2_年份区间() {
        assertEquals(Map.of(2001,9.0),data().countHistory("apple",2001,2001));
    }
    @Test void q2_相对频率() {
        assertEquals(.03,data().weightHistory("apple").get(2000),1e-10);
    }
}
