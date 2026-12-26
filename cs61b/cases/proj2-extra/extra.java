import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_静音保持() {
        var s = new GuitarString(441);
        for(int i=0;i<500;i++) { s.tic(); assertEquals(0,s.sample(),1e-12); }
    }
    @Test void q1_非整数周期与振幅() {
        var s = new GuitarString(8000);
        s.pluck();
        double a=s.sample(); s.tic(); double b=s.sample();
        assertNotEquals(a,b,"拨弦后应有变化");
        for(int i=1;i<6;i++) { assertTrue(Math.abs(s.sample())<=0.5); s.tic(); }
        assertEquals(.996*(a+b)/2,s.sample(),1e-9);
    }
}
