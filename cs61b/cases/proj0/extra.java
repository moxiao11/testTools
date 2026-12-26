import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_移动保留寿命() {
        var fire = new Particle(ParticleFlavor.FIRE);
        fire.lifespan = 4;
        var dest = new Particle(ParticleFlavor.EMPTY);
        fire.moveInto(dest);
        assertEquals(4,dest.lifespan);
        assertEquals(ParticleFlavor.FIRE,dest.flavor);
        assertEquals(-1,fire.lifespan);
        assertEquals(ParticleFlavor.EMPTY,fire.flavor);
    }
    @Test void q2_沙子不穿墙() {
        var wall = new Particle(ParticleFlavor.BARRIER);
        var p = new Particle(ParticleFlavor.SAND);
        p.fall(Map.of(Direction.DOWN,wall));
        assertEquals(ParticleFlavor.BARRIER,wall.flavor);
        assertEquals(ParticleFlavor.SAND,p.flavor);
    }
    @Test void q2_正下方为空() {
        var dest = new Particle(ParticleFlavor.EMPTY);
        new Particle(ParticleFlavor.SAND).fall(Map.of(Direction.DOWN,dest));
        assertEquals(ParticleFlavor.SAND,dest.flavor);
    }
    @Test void q3_新粒子初始寿命() {
        Particle.LIFESPANS.forEach((flavor,life) -> assertEquals(life,new Particle(flavor).lifespan));
    }
}
