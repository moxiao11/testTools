import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import main.*;
class MoChecks {
    private NGramMap data() {
        return new NGramMap("mograde/words.txt","mograde/years.txt");
    }
    @Test void q1_年份升序与闭区间() {
        var s = new TimeSeries();
        s.put(2001,4.0); s.put(2000,1.0); s.put(1999,5.0);
        var t = new TimeSeries(s,2000,2001);
        assertEquals(List.of(2000,2001),t.years());
        assertEquals(List.of(1.0,4.0),t.data());
    }
    @Test void q1_缺少分母() {
        var s = new TimeSeries();
        s.put(2000,1.0);
        assertThrows(IllegalArgumentException.class,() -> s.dividedBy(new TimeSeries()));
    }
    @Test void q1_合并不修改原表() {
        var a = new TimeSeries(); var b = new TimeSeries();
        a.put(2000,1.0); b.put(2001,2.0);
        assertEquals(Map.of(2000,1.0,2001,2.0),a.plus(b));
        assertEquals(1,a.size()); assertEquals(1,b.size());
    }
    @Test void q2_未知词() { assertTrue(data().countHistory("absent").isEmpty()); }
    @Test void q2_副本() {
        var map = data();
        map.countHistory("lime").clear();
        assertEquals(8.0,map.countHistory("lime").get(2000));
    }
    @Test void q2_多词相加() {
        var h = data().summedWeightHistory(List.of("apple","pear","absent"));
        assertEquals(.05,h.get(2000),1e-10);
        assertEquals(.013,h.get(2001),1e-10);
    }
}
