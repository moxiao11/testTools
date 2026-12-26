import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

class MoChecks {
    @Test void q1_覆写相等的不同对象() {
        var m = new hashmap.MyHashMap<String,Integer>();
        m.put(new String("key"), 1);
        m.put(new String("key"), 2);
        assertEquals(1, m.size());
        assertEquals(2, m.get("key"));
    }
    @Test void q1_清空后重新插入() {
        var m = new hashmap.MyHashMap<Integer,String>();
        m.put(-1, "a");
        m.clear();
        assertFalse(m.containsKey(-1));
        m.put(-1, "b");
        assertEquals("b", m.get(-1));
        assertEquals(1, m.size());
    }
    @Test void q1_随机操作与标准容器对照() {
        var random = new Random(61);
        var m = new hashmap.MyHashMap<Integer,Integer>();
        var expected = new TreeMap<Integer,Integer>();
        for (int i = 0; i < 500; i++) {
            int key = random.nextInt(101)-50;
            m.put(key, i);
            expected.put(key, i);
            assertEquals(expected.size(), m.size());
            for (int k : expected.keySet()) assertEquals(expected.get(k), m.get(k), "key="+k);
        }
    }
    @Test void q2_删除不存在的键() {
        var m = new hashmap.MyHashMap<Integer,String>();
        m.put(0,"zero");
        assertNull(m.remove(5));
        assertEquals(Set.of(0), m.keySet());
        assertEquals("zero", m.remove(0));
        assertTrue(m.keySet().isEmpty());
    }
    @Test void q2_迭代器不漏键() {
        var m = new hashmap.MyHashMap<Integer,Integer>();
        for (int k : List.of(5, 4, 6, 2)) m.put(k, k);
        List<Integer> keys = new ArrayList<>();
        for (int k : m) keys.add(k);
        Collections.sort(keys);
        assertEquals(List.of(2, 4, 5, 6), keys);
    }
    record Key(int value) {
        public int hashCode() { return Integer.MIN_VALUE; }
    }
    @Test void q1_同桶冲突与负哈希值() {
        var m = new hashmap.MyHashMap<Key,Integer>(3, .5);
        for (int i=0; i<80; i++) m.put(new Key(i),i);
        for (int i=0; i<80; i++) assertEquals(i, m.get(new Key(i)));
    }
}
