// a comment with a { brace
struct Point {
    x: i32,
}

trait Shape {
    fn area(&self) -> f64;
}

fn main() {
    let s = "}";
    if true {
        println!("{}", s);
    }
}
