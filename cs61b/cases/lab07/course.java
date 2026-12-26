import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import timing.*;
class MoChecks {
    private void range(TimingData table, int start, int last, boolean list) {
        int n = start;
        for (var trial : table.trials()) {
            assertEquals(n, trial.N());
            assertEquals(list ? n : 1, trial.ops());
            assertTrue(Double.isFinite(trial.seconds()) && trial.seconds() >= 0);
            n *= 2;
        }
        assertTrue(n/2 == last || (last == 128000 && n/2 == 64000), "请检查最后一行的 N");
    }
    @Test void q1_第一组倍增() { range(Experiments.timeSp16fp9p1(),4000,128000,false); }
    @Test void q1_第二组倍增() { range(Experiments.timeSp16fp9p2(),1000000,128000000,false); }
    @Test void q1_递归() { range(Experiments.timeMsf(),1000000,64000000,false); }
    @Test void q1_嵌套循环() { range(Experiments.timeSp16fp9p5(),1000,32000,false); }
    @Test void q2_每次追加计一次操作() { range(Experiments.timeAListConstruction(),1000,128000,true); }
}
