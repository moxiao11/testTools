import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import lab9algorithms.*;
import lab9lib.Lab9Graph;
class MoChecks {
    private Lab9Graph sample() {
        var g = new Lab9Graph();
        g.addEdge("a","c",11); g.addEdge("a","b",3); g.addEdge("b","c",2);
        g.addNode("z");
        return g;
    }
    @Test void q1_有环图不重复访问() {
        var d = new Lab9DFS(sample(),"a");
        assertEquals(3,d.preOrder().size());
        assertEquals(Set.of("a","b","c"),new HashSet<>(d.postOrder()));
        assertFalse(d.reachable("z"));
    }
    @Test void q2_按边数而非权重() {
        var b = new Lab9BFS(sample(),"a");
        assertEquals(1,b.distTo("c"));
        assertEquals(0,b.distTo("a"));
        assertFalse(b.reachable("z"));
    }
    @Test void q3_更新优先级() {
        var d = new Lab9Dijkstras(sample(),"a");
        assertEquals(5,d.distTo("c"));
        assertEquals(List.of("a","b","c"),d.shortestPathTo("c"));
    }
    @Test void q3_孤立源点() {
        var d = new Lab9Dijkstras(sample(),"z");
        assertEquals(List.of("z"),d.shortestPathTo("z"));
        assertFalse(d.hasPathTo("a"));
        assertThrows(IllegalArgumentException.class, () -> d.distTo("a"));
    }
}
