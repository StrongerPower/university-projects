import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CircleTest {

    @Test
    public void testDefaultConstructor() {
        Circle circle = new Circle();
        assertEquals(0, circle.getCenterX());
        assertEquals(0, circle.getCenterY());
        assertEquals(1, circle.getRadius());
    }

    @Test
    public void testTwoParameterConstructor() {
        Circle circle = new Circle(3, 4);
        assertEquals(3, circle.getCenterX());
        assertEquals(4, circle.getCenterY());
        assertEquals(1, circle.getRadius());
    }

    @Test
    public void testThreeParameterConstructor() {
        Circle circle = new Circle(1, 2, 5);
        assertEquals(1, circle.getCenterX());
        assertEquals(2, circle.getCenterY());
        assertEquals(5, circle.getRadius());
    }

    @Test
    public void testAreaCalculation() {
        Circle circle = new Circle(0, 0, 2);
        double expectedArea = Math.PI * 2 * 2; // π * r^2
        assertEquals(expectedArea, circle.calculateArea(), 0.001);
    }

    @Test
    public void testPerimeterCalculation() {
        Circle circle = new Circle(0, 0, 2);
        double expectedPerimeter = 2 * Math.PI * 2; // 2 * π * r
        assertEquals(expectedPerimeter, circle.calculatePerimeter(), 0.001);
    }

    @Test
    public void testPointInCircle() {
        Circle circle = new Circle(0, 0, 5);

        // Point inside circle
        assertEquals(1, circle.pointPosition(3, 3)); // distance = sqrt(18) ≈ 4.24 < 5, so inside

        // Point on circle (within epsilon)
        assertEquals(0, circle.pointPosition(5, 0)); // distance = 5, exactly on border
        assertEquals(0, circle.pointPosition(3, 4)); // distance = 5, exactly on border (3^2 + 4^2 = 25)

        // Point outside circle
        assertEquals(-1, circle.pointPosition(6, 0)); // distance = 6 > 5, outside
    }

    @Test
    public void testPointPositionWithEpsilon() {
        Circle circle = new Circle(0, 0, 5);

        // Test with custom epsilon
        assertEquals(0, circle.pointPosition(5, 0, 0.1)); // on border
        assertEquals(0, circle.pointPosition(4.95, 0, 0.1)); // within epsilon of border
    }

    @Test
    public void testPointPositionWithPointObject() {
        Circle circle = new Circle(0, 0, 5);
        Point insidePoint = new Point(3, 3);
        Point borderPoint = new Point(5, 0);
        Point outsidePoint = new Point(6, 0);

        assertEquals(1, circle.pointPosition(insidePoint)); // inside
        assertEquals(0, circle.pointPosition(borderPoint)); // on border
        assertEquals(-1, circle.pointPosition(outsidePoint)); // outside

        // Test with epsilon
        assertEquals(0, circle.pointPosition(borderPoint, 0.1)); // on border with epsilon
    }
}
