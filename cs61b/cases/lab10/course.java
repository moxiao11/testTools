import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    record Sample(int value) implements Oomage {
        public int hashCode() { return value; }
        public void draw(double x, double y, double scale) { }
    }
    @Test void q3_均匀覆盖十个桶() {
        List<Oomage> samples = new ArrayList<>();
        for (int n=-50;n<50;n++) samples.add(new Sample(n));
        assertTrue(OomageTestUtility.haveNiceHashCodeSpread(samples,10));
    }
    @Test void q3_集中到同一个桶() {
        List<Oomage> samples = new ArrayList<>();
        for (int n=0;n<100;n++) samples.add(new Sample(n*10));
        assertFalse(OomageTestUtility.haveNiceHashCodeSpread(samples,10));
    }
}
