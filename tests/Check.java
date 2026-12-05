import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.Locale;
import jp.kurashina.kaishaname.KaishaName;

public final class Check {
    public static void main(String[] args) {
        try {
            KaishaName.analyze(null);
            throw new AssertionError("Expected NullPointerException");
        } catch (NullPointerException expected) {
            // Null is the only non-string input accepted by the static signature.
        }
        for (String argument : args) {
            String input = new String(Base64.getDecoder().decode(argument), StandardCharsets.UTF_8);
            KaishaName.Result result = KaishaName.analyze(input);
            System.out.println(String.join("\t",
                encode(result.getOriginal()),
                encode(result.getNormalized()),
                encode(result.getCorporateType()),
                encode(result.getBaseName()),
                encode(result.getTrailing()),
                result.getPosition().name().toLowerCase(Locale.ROOT)));
        }
    }

    private static String encode(String value) {
        return value == null ? "-" : Base64.getEncoder().encodeToString(value.getBytes(StandardCharsets.UTF_8));
    }
}
