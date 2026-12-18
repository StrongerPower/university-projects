public class Circle {
    private Point center;
    private double radius;

    // 1) 无参构造方法，圆心点默认为(0,0)，半径默认为1
    public Circle() {
        this.center = new Point(0, 0);
        this.radius = 1;
    }

    // 2) 两参数构造方法，接收x,y参数作为圆心坐标。半径默认为1
    public Circle(double x, double y) {
        this.center = new Point(x, y);
        this.radius = 1;
    }

    // 3) 三参数构造方法，接收x,y参数作为圆心坐标，radius参数为半径
    public Circle(double x, double y, double radius) {
        this.center = new Point(x, y);
        this.radius = radius;
    }

    // 计算圆形面积
    public double calculateArea() {
        return Math.PI * radius * radius;
    }

    // 计算圆形周长
    public double calculatePerimeter() {
        return 2 * Math.PI * radius;
    }

    // 判断点位置：1表示在圆内，0表示在圆周上，-1表示在圆外
    public int pointPosition(double x, double y) {
        return pointPosition(x, y, 0.0001); // 默认使用很小的epsilon值
    }

    // 判断点位置，带epsilon参数
    public int pointPosition(double x, double y, double epsilon) {
        double distance = Math.sqrt(Math.pow(x - center.getX(), 2) + Math.pow(y - center.getY(), 2));

        if (Math.abs(distance - radius) <= epsilon) {
            // 在圆周上（与圆周距离小于epsilon）
            return 0;
        } else if (distance < radius) {
            // 在圆内
            return 1;
        } else {
            // 在圆外
            return -1;
        }
    }

    // 使用Point对象判断点位置
    public int pointPosition(Point point) {
        return pointPosition(point.getX(), point.getY());
    }

    // 使用Point对象和epsilon参数判断点位置
    public int pointPosition(Point point, double epsilon) {
        return pointPosition(point.getX(), point.getY(), epsilon);
    }

    // Getter方法
    public double getCenterX() {
        return center.getX();
    }

    public double getCenterY() {
        return center.getY();
    }

    public Point getCenter() {
        return center;
    }

    public double getRadius() {
        return radius;
    }

    // Setter方法
    public void setCenter(double centerX, double centerY) {
        this.center = new Point(centerX, centerY);
    }

    public void setRadius(double radius) {
        this.radius = radius;
    }
}
