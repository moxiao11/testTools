import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_单列累计() {
        assertArrayEquals(new double[]{2,5,6},SeamCarver.computeM(new double[][]{{2,3,1}})[0]);
    }
    @Test void q1_不允许左右穿越() {
        var m = SeamCarver.computeM(new double[][]{{7,1},{6,2},{1,3}});
        assertArrayEquals(new double[]{7,7},m[0]);
        assertArrayEquals(new double[]{6,3},m[1]);
        assertArrayEquals(new double[]{1,4},m[2]);
    }
    @Test void q2_单行() {
        assertArrayEquals(new int[]{1},SeamCarver.findSeamFromM(new double[][]{{5},{2},{3}}));
    }
    @Test void q2_非方阵回溯() {
        var m = new double[][]{{7,7},{6,3},{1,4}};
        assertArrayEquals(new int[]{2,1},SeamCarver.findSeamFromM(m));
    }
}
