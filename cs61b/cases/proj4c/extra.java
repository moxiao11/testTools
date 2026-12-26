import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    private String query(int from, int to, int k, String... words) {
        var handler = main.AutograderBuddy.getHyponymsHandler("mograde/words.txt","mograde/years.txt",
                "mograde/synsets.txt","mograde/hyponyms.txt");
        return handler.handle(new browser.NgordnetQuery(List.of(words),from,to,k));
    }
    @Test void q1_合并重复起点行() {
        assertEquals("[apple, lime, pear, plum, pome, wild_pear]",query(1998,1999,0,"fruit"));
    }
    @Test void q1_同形词不带入无关上位词() { assertEquals("[lime]",query(0,0,0,"lime")); }
    @Test void q2_按词取交集而非节点() { assertEquals("[lime]",query(0,0,0,"fruit","green")); }
    @Test void q2_交集为空() { assertEquals("[]",query(0,0,0,"pear","plum")); }
}
