import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    private String query(int from, int to, int k, String... words) {
        var handler = main.AutograderBuddy.getHyponymsHandler("mograde/words.txt","mograde/years.txt",
                "mograde/synsets.txt","mograde/hyponyms.txt");
        return handler.handle(new browser.NgordnetQuery(List.of(words),from,to,k));
    }
    @Test void q1_先按次数选再按字母排序() {
        assertEquals("[apple, lime]",query(2000,2000,2,"fruit"));
    }
    @Test void q1_累计原始次数() { assertEquals("[apple]",query(2000,2001,1,"fruit")); }
    @Test void q1_先取交集() { assertEquals("[apple, pear]",query(2000,2001,2,"fruit","orchard")); }
}
