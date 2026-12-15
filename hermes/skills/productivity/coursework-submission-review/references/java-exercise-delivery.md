# Java exercise deliverables (Thai vocational coursework)

Recipe for turning a `weekN_noM` sheet into files that compile, run and get marked.

## Toolchain in the sandbox

No JDK is preinstalled. `openjdk-*-jdk-headless` may be absent from the package index while the
meta-package resolves:

```bash
apt-get update -qq && apt-get install -y -qq --no-install-recommends default-jdk-headless
javac -version   # 21.x
```

Install once per sandbox life; re-check `which javac` instead of reinstalling blind. Purge with
`apt-get remove --purge default-jdk-headless` only if disk matters — it is ~290 MB, and the
course keeps producing exercises.

## Answer-file shape

```java
public class week4_no2 {              // file name == class name == sheet number
    public static void main(String[] args) {
        int sum = 0;

        for (int i = 1; i <= 10; i += 2) {   // the form the sheet names stays live
            System.out.println(i);
            sum += i;
        }

        /* --- แบบ While Loop ---            // alternatives commented, not deleted
        int i = 1;
        while (i <= 10) { System.out.println(i); sum += i; i += 2; }
        */

        System.out.println("ผลรวมเลขคี่ = " + sum);   // required line, wording verbatim
    }
}
```

- Number the printables from 1, print one value per line when the sheet shows a column.
- Odd/even series: `for (int i = 1 … i += 2)` / `for (int i = 2 … i += 2)`; do not branch inside
  the body on `i % 2` when the step already encodes it.
- Keep `sum` as `int`; the sheets stay under 10^4.

## Verify loop

```bash
cd /shared/out/week4 && javac -encoding UTF-8 *.java \
  && for c in week3_no1 week4_no1 week4_no2 week4_no3; do echo "=== $c ==="; java $c; done \
  | tee week4_output.txt
rm -f *.class
zip -q week4.zip week*_no*.java week4_output.txt
```

Quote the stdout in the reply, one short line per file, and call out anything the sheet expects
that the run contradicts. Never state a total you did not see printed.

## Delivering in chat

- Attach the zip (sources + run log) with `MEDIA:/absolute/path.zip`; do not paste whole files in
  the message — this user pays per token and reads on a phone.
- Two or three bullets of what each file prints, then the pitfalls worth knowing before the exam
  (e.g. a `continue`-based `while` running one past the limit).
- Keep it Thai and short; the code speaks for itself.

## Slide decks of examples

When the attachment is a lecture deck (Ex_for, Continue_1, Break_1, NumFormat, array demos,
method demos): reproduce each example as its own runnable class under `examples/`, fix the
incomplete ones (a missing helper class, a `}` split across lines by the PDF), compile the set
with `*.java` so cross-file references resolve, and log the whole run to one text file. Report the
output of each class — that log is what the user revises from.
