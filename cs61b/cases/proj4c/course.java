import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    private String query(int from, int to, int k, String... words) {
        var handler = main.AutograderBuddy.getHyponymsHandler("mograde/words.txt","mograde/years.txt",
                "mograde/synsets.txt","mograde/hyponyms.txt");
        return handler.handle(new browser.NgordnetQuery(List.of(words),from,to,k));
    }
    @Test void q1_同义词() { assertEquals("[apple, pome]",query(0,0,0,"apple")); }
    @Test void q1_多层下位词() { assertEquals("[pear, wild_pear]",query(0,0,0,"pear")); }
    @Test void q2_多词交集() {
        assertEquals("[apple, pear, pome, wild_pear]",query(0,0,0,"fruit","orchard"));
    }
}
