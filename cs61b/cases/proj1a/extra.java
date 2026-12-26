import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_发现移除方向错误() { Probe.detects("remove"); }
    @Test void q1_发现非法下标异常() { Probe.detects("bounds"); }
    @Test void q1_发现递归取值总为空() { Probe.detects("recursive"); }
}
