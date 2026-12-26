import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    private String query(int from, int to, int k, String... words) {
        var handler = main.AutograderBuddy.getHyponymsHandler("mograde/words.txt","mograde/years.txt",
                "mograde/synsets.txt","mograde/hyponyms.txt");
        return handler.handle(new browser.NgordnetQuery(List.of(words),from,to,k));
    }
    @Test void q1_忽略零次的词() { assertEquals("[apple, pear, plum]",query(2001,2001,9,"fruit")); }
    @Test void q1_区间无数据() { assertEquals("[]",query(1995,1998,5,"fruit")); }
    @Test void q1_零时忽略年份() { assertEquals("[pear, wild_pear]",query(1990,1991,0,"pear")); }
    @Test void q1_合并多个年份() { assertEquals("[apple, lime, pear]",query(2000,2001,3,"fruit")); }
}
