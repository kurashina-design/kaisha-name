package jp.kurashina.kaishaname;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;

/** Normalizes Japanese corporate names and extracts a corporate type. */
public final class KaishaName {
    private static final String BOUNDARY_SPACE = "\t\n\u000B\f\r \u3000";
    private static final List<Rule> RULES = loadRules();

    private KaishaName() {}

    public enum Position {
        PREFIX, SUFFIX, NONE, AMBIGUOUS
    }

    public static final class Result {
        private final String original;
        private final String normalized;
        private final String corporateType;
        private final String baseName;
        private final Position position;

        private Result(String original, String normalized, String corporateType, String baseName, Position position) {
            this.original = original;
            this.normalized = normalized;
            this.corporateType = corporateType;
            this.baseName = baseName;
            this.position = position;
        }

        public String getOriginal() { return original; }
        public String getNormalized() { return normalized; }
        public String getCorporateType() { return corporateType; }
        public String getBaseName() { return baseName; }
        public Position getPosition() { return position; }
    }

    /**
     * Detects the corporate type at the start or end of a name and normalizes the name.
     *
     * @param original the company name to analyze
     * @return the original input and the analysis result
     * @throws NullPointerException if {@code original} is null
     */
    public static Result analyze(String original) {
        Objects.requireNonNull(original, "Company name must be a string");
        String name = trimBoundary(original);
        Rule prefix = findRule(name, true);
        if (prefix != null && prefix.surface.equals(name)) {
            return new Result(original, prefix.display, prefix.corporateType, "", Position.PREFIX);
        }

        Rule suffix = findRule(name, false);
        if (prefix != null && suffix != null) {
            return new Result(original, name, null, name, Position.AMBIGUOUS);
        }
        if (prefix != null) {
            String baseName = trimBoundary(name.substring(prefix.surface.length()));
            return new Result(original, prefix.display + baseName, prefix.corporateType, baseName, Position.PREFIX);
        }
        if (suffix != null) {
            String baseName = trimBoundary(name.substring(0, name.length() - suffix.surface.length()));
            return new Result(original, baseName + suffix.display, suffix.corporateType, baseName, Position.SUFFIX);
        }
        return new Result(original, name, null, name, Position.NONE);
    }

    private static Rule findRule(String name, boolean prefix) {
        for (Rule rule : RULES) {
            if (prefix ? name.startsWith(rule.surface) : name.endsWith(rule.surface)) {
                return rule;
            }
        }
        return null;
    }

    private static String trimBoundary(String value) {
        int start = 0;
        int end = value.length();
        while (start < end && BOUNDARY_SPACE.indexOf(value.charAt(start)) >= 0) {
            start++;
        }
        while (end > start && BOUNDARY_SPACE.indexOf(value.charAt(end - 1)) >= 0) {
            end--;
        }
        return value.substring(start, end);
    }

    private static List<Rule> loadRules() {
        InputStream resource = KaishaName.class.getResourceAsStream("rules.tsv");
        if (resource == null) {
            throw new IllegalStateException("Missing corporate type rules");
        }
        List<Rule> rules = new ArrayList<>();
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(resource, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                String[] fields = line.split("\t", 3);
                String surface = fields[0];
                String display = fields[1];
                String corporateType = fields.length == 3 ? fields[2] : display;
                if (surface.length() > 2 && surface.startsWith("（") && surface.endsWith("）")) {
                    // Full-width parenthesized forms also match half-width and mixed parentheses.
                    String inner = surface.substring(1, surface.length() - 1);
                    for (String opening : new String[] {"（", "("}) {
                        for (String closing : new String[] {"）", ")"}) {
                            rules.add(new Rule(opening + inner + closing, display, corporateType));
                        }
                    }
                } else {
                    rules.add(new Rule(surface, display, corporateType));
                }
            }
        } catch (IOException exception) {
            throw new IllegalStateException("Cannot load corporate type rules", exception);
        }
        rules.sort(Comparator.comparingInt((Rule rule) -> rule.surface.length()).reversed());
        return Collections.unmodifiableList(rules);
    }

    private static final class Rule {
        final String surface;
        final String display;
        final String corporateType;

        Rule(String surface, String display, String corporateType) {
            this.surface = surface;
            this.display = display;
            this.corporateType = corporateType;
        }
    }
}
