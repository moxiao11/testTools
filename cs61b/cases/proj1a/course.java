import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_基准实现通过() { assertEquals(0,Probe.failures("")); }
    @Test void q1_发现队尾插到了队首() { Probe.detects("addLast"); }
}
