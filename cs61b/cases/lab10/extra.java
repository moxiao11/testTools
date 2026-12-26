import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import lab10algorithms.*;
import lab10lib.Lab10Graph;
class MoChecks {
    private Lab10Graph sample() {
        var g = new Lab10Graph();
        g.addEdge("a","c",11); g.addEdge("a","b",3); g.addEdge("b","c",2);
        g.addNode("z");
        return g;
    }
    @Test void q2_相等对象的散列值() {
        var a = new SimpleOomage(255,0,55);
        var b = new SimpleOomage(255,0,55);
        assertEquals(a,b);
        assertEquals(a.hashCode(),b.hashCode());
        assertNotEquals(a,new SimpleOomage(55,0,255));
    }
    @Test void q2_遍历所有合法颜色() {
        var values = new HashSet<Integer>();
        for (int r=0;r<=255;r+=5) for (int g=0;g<=255;g+=5) for (int b=0;b<=255;b+=5)
            assertTrue(values.add(new SimpleOomage(r,g,b).hashCode()),"颜色散列值重复");
    }
    @Test void q1_更新优先级() {
        var d = new Lab10Dijkstras(sample(),"a");
        assertEquals(5,d.distTo("c"));
        assertEquals(List.of("a","b","c"),d.shortestPathTo("c"));
    }
    @Test void q1_孤立源点() {
        var d = new Lab10Dijkstras(sample(),"z");
        assertEquals(List.of("z"),d.shortestPathTo("z"));
        assertFalse(d.hasPathTo("a"));
        assertThrows(IllegalArgumentException.class, () -> d.distTo("a"));
    }
    record Sample(int value) implements Oomage {
        public int hashCode() { return value; }
        public void draw(double x, double y, double scale) { }
    }
    private boolean spread(int... counts) {
        List<Oomage> samples = new ArrayList<>();
        for (int bucket=0;bucket<counts.length;bucket++)
            for (int j=0;j<counts[bucket];j++) samples.add(new Sample(bucket-counts.length));
        return OomageTestUtility.haveNiceHashCodeSpread(samples, counts.length);
    }
    @Test void q3_恰在上下界() { assertTrue(spread(40,2,30,28)); }
    @Test void q3_低于下界() { assertFalse(spread(39,1,30,30)); }
    @Test void q3_高于上界() { assertFalse(spread(41,19,20,20)); }
}
