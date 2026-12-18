public class CircleDemo {
    public static void main(String[] args) {
        // 演示Circle类的使用

        // 1. 无参构造方法，圆心(0,0)，半径1
        Circle circle1 = new Circle();
        System.out.println("Circle1 - Center: (" + circle1.getCenterX() + ", " + circle1.getCenterY() + "), Radius: " + circle1.getRadius());
        System.out.println("Area: " + circle1.calculateArea());
        System.out.println("Perimeter: " + circle1.calculatePerimeter());

        System.out.println();

        // 2. 两参数构造方法，圆心(2,3)，半径1（默认）
        Circle circle2 = new Circle(2, 3);
        System.out.println("Circle2 - Center: (" + circle2.getCenterX() + ", " + circle2.getCenterY() + "), Radius: " + circle2.getRadius());
        System.out.println("Area: " + circle2.calculateArea());
        System.out.println("Perimeter: " + circle2.calculatePerimeter());

        System.out.println();

        // 3. 三参数构造方法，圆心(1,1)，半径5
        Circle circle3 = new Circle(1, 1, 5);
        System.out.println("Circle3 - Center: (" + circle3.getCenterX() + ", " + circle3.getCenterY() + "), Radius: " + circle3.getRadius());
        System.out.println("Area: " + circle3.calculateArea());
        System.out.println("Perimeter: " + circle3.calculatePerimeter());

        System.out.println();

        System.out.println();

        // 4. 判断点位置
        Point testPoint1 = new Point(2, 2);  // 应该在circle3内
        Point testPoint2 = new Point(6, 1);  // 应该在circle3边缘
        Point testPoint3 = new Point(10, 10); // 应该在circle3外

        System.out.println("Testing point positions relative to Circle3:");
        System.out.println("Point " + testPoint1 + " position: " + circle3.pointPosition(testPoint1.getX(), testPoint1.getY()));
        System.out.println("Point " + testPoint2 + " position: " + circle3.pointPosition(testPoint2.getX(), testPoint2.getY()));
        System.out.println("Point " + testPoint3 + " position: " + circle3.pointPosition(testPoint3.getX(), testPoint3.getY()));

        // 使用Point对象进行位置判断
        System.out.println("Using Point object:");
        System.out.println("Point " + testPoint1 + " position: " + circle3.pointPosition(testPoint1));
        System.out.println("Point " + testPoint2 + " position: " + circle3.pointPosition(testPoint2));
        System.out.println("Point " + testPoint3 + " position: " + circle3.pointPosition(testPoint3));
    }
}
