package jp.kurashina.kaishaname;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/** Normalizes Japanese corporate names and extracts a corporate type. */
public final class KaishaName {
    private static final List<String> BRANCH_ENDINGS = Arrays.asList(
        "支店", "営業所", "出張所", "支所", "支社", "事業部", "事業本部", "物流センター",
        "営業部", "企画部", "総務部", "管理部", "販売部", "製造部", "工事部", "開発部", "経営企画室");
    private static final String BOUNDARY_SPACE = "\t\n\u000B\f\r \u3000";
    // In a registered trade name, a space may separate only words written in romaji
    // (guidance of the Ministry of Justice).
    private static final String ROMAJI_SYMBOLS = "&'\u2019,-\u2010.\u30FB\uFF06\uFF07\uFF0C\uFF0D\uFF0E\uFF65";
    private static final List<Rule> RULES = loadRules();
    private static final Map<String, RegisteredName> REGISTERED = loadRegistered();

    private KaishaName() {}

    public enum Position {
        PREFIX, SUFFIX, MIDDLE, NONE, AMBIGUOUS
    }

    public static final class Result {
        private final String original;
        private final String normalized;
        private final String corporateType;
        private final String baseName;
        private final String trailing;
        private final Position position;

        private Result(String original, String normalized, String corporateType, String baseName,
                       String trailing, Position position) {
            this.original = original;
            this.normalized = normalized;
            this.corporateType = corporateType;
            this.baseName = baseName;
            this.trailing = trailing;
            this.position = position;
        }

        public String getOriginal() { return original; }
        public String getNormalized() { return normalized; }
        public String getCorporateType() { return corporateType; }
        public String getBaseName() { return baseName; }
        /** @return text after the corporate type that is not part of the name, or null */
        public String getTrailing() { return trailing; }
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
        Result result = analyzeRules(original);
        String name = result.normalized;
        for (int end = name.length(); end >= 0; end--) {
            if (end != name.length() && !isSpace(name.charAt(end))) {
                continue;
            }
            String body = name.substring(0, end);
            RegisteredName entry = REGISTERED.get(registeredKey(body));
            if (entry == null) {
                continue;
            }
            String rest = name.substring(end);
            String trailing = trimStart(rest);
            if (entry.position != Position.MIDDLE) {
                int step = entry.position == Position.PREFIX ? 1 : -1;
                int index = step == 1 ? 0 : body.length() - 1;
                int width = entry.width;
                while (width > 0) {
                    width -= registeredKey(body.substring(index, index + 1)).length();
                    index += step;
                }
                body = step == 1 ? trimStart(body.substring(index)) : body.substring(0, index + 1);
            }
            return new Result(original, name, entry.corporateType, trimEnd(body),
                trailing.isEmpty() ? null : trailing, entry.position);
        }
        return result;
    }

    private static Result analyzeRules(String original) {
        Objects.requireNonNull(original, "Company name must be a string");
        String name = trimBoundary(original);
        Rule prefix = findRule(name, true);
        if (prefix != null && prefix.surface.equals(name)) {
            return new Result(original, prefix.display, prefix.corporateType, "", null, Position.PREFIX);
        }

        Rule suffix = findRule(name, false);
        if (prefix != null && suffix != null) {
            return new Result(original, name, null, name, null, Position.AMBIGUOUS);
        }
        if (prefix != null) {
            String body = trimStart(name.substring(prefix.surface.length()));
            int[] split = findTrailingSplit(body);
            String baseName = split == null ? body : body.substring(0, split[0]);
            String trailing = split == null ? null : body.substring(split[1]);
            Position position = trailing == null && !BRANCH_ENDINGS.contains(baseName)
                && BRANCH_ENDINGS.stream().anyMatch(baseName::endsWith) ? Position.AMBIGUOUS : Position.PREFIX;
            return new Result(original, prefix.display + body, prefix.corporateType, baseName, trailing,
                position);
        }
        if (suffix != null) {
            String baseName = trimEnd(name.substring(0, name.length() - suffix.surface.length()));
            return new Result(original, baseName + suffix.display, suffix.corporateType, baseName, null,
                Position.SUFFIX);
        }

        List<Integer> positions = new ArrayList<>();
        List<Rule> inner = new ArrayList<>();
        int index = 0;
        while (index < name.length()) {
            Rule rule = findRuleAt(name, index);
            if (rule != null) {
                positions.add(index);
                inner.add(rule);
                index += rule.surface.length();
            } else {
                index++;
            }
        }
        if (inner.size() == 1) {
            Rule rule = inner.get(0);
            int start = positions.get(0);
            String baseName = trimEnd(name.substring(0, start));
            String rest = name.substring(start + rule.surface.length());
            return new Result(original, baseName + rule.display + rest, rule.corporateType, baseName,
                trimStart(rest), Position.SUFFIX);
        }
        return new Result(original, name, null, name, null, inner.isEmpty() ? Position.NONE : Position.AMBIGUOUS);
    }

    /** Returns the start and end of the first space run that is not between romaji words, or null. */
    private static int[] findTrailingSplit(String body) {
        int index = 0;
        while (index < body.length()) {
            if (!isSpace(body.charAt(index))) {
                index++;
                continue;
            }
            int end = index;
            while (end < body.length() && isSpace(body.charAt(end))) {
                end++;
            }
            if (!(isRomaji(body.charAt(index - 1)) && isRomaji(body.charAt(end)))) {
                return new int[] {index, end};
            }
            index = end;
        }
        return null;
    }

    private static boolean isRomaji(char c) {
        return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')
            || (c >= '\uFF21' && c <= '\uFF3A') || (c >= '\uFF41' && c <= '\uFF5A') || (c >= '\uFF10' && c <= '\uFF19')
            || ROMAJI_SYMBOLS.indexOf(c) >= 0;
    }

    private static Rule findRuleAt(String name, int index) {
        for (Rule rule : RULES) {
            if (name.startsWith(rule.surface, index)) {
                return rule;
            }
        }
        return null;
    }

    private static Rule findRule(String name, boolean prefix) {
        for (Rule rule : RULES) {
            if (prefix ? name.startsWith(rule.surface) : name.endsWith(rule.surface)) {
                return rule;
            }
        }
        return null;
    }

    private static boolean isSpace(char c) {
        return BOUNDARY_SPACE.indexOf(c) >= 0;
    }

    /** Key for matching registered names: ignores spaces and compatibility forms such as full-width letters. */
    private static String registeredKey(String value) {
        String folded = Normalizer.normalize(value, Normalizer.Form.NFKC);
        StringBuilder key = new StringBuilder(folded.length());
        for (int i = 0; i < folded.length(); i++) {
            if (!isSpace(folded.charAt(i))) {
                key.append(folded.charAt(i));
            }
        }
        return key.toString();
    }

    private static Map<String, RegisteredName> loadRegistered() {
        InputStream resource = KaishaName.class.getResourceAsStream("registered.tsv");
        if (resource == null) {
            throw new IllegalStateException("Missing registered names");
        }
        Map<String, RegisteredName> entries = new HashMap<>();
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(resource, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                String[] fields = line.split("\t", -1);
                String key = registeredKey(fields[0]);
                entries.put(key, new RegisteredName(fields[1], Position.valueOf(fields[2].toUpperCase(java.util.Locale.ROOT)),
                    key.length() - registeredKey(fields[3]).length()));
            }
        } catch (IOException exception) {
            throw new IllegalStateException("Cannot load registered names", exception);
        }
        return Collections.unmodifiableMap(entries);
    }

    private static final class RegisteredName {
        final String corporateType;
        final Position position;
        final int width;

        RegisteredName(String corporateType, Position position, int width) {
            this.corporateType = corporateType;
            this.position = position;
            this.width = width;
        }
    }

    private static String trimStart(String value) {
        int start = 0;
        while (start < value.length() && isSpace(value.charAt(start))) {
            start++;
        }
        return value.substring(start);
    }

    private static String trimEnd(String value) {
        int end = value.length();
        while (end > 0 && isSpace(value.charAt(end - 1))) {
            end--;
        }
        return value.substring(0, end);
    }

    private static String trimBoundary(String value) {
        return trimEnd(trimStart(value));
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
