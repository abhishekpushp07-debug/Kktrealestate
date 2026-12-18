import { readChoice, readJSON, writeJSON } from "./storage";

beforeEach(() => localStorage.clear());

test("corrupted JSON falls back instead of throwing", () => {
  localStorage.setItem("k", "{not json");
  expect(readJSON("k", [])).toEqual([]);
  localStorage.setItem("k", "null");
  expect(readJSON("k", {})).toEqual({});
  expect(readJSON("missing", "fb")).toBe("fb");
});

test("round trip and unavailable storage", () => {
  writeJSON("k", { a: [1] });
  expect(readJSON("k", null)).toEqual({ a: [1] });
  const broken = {
    getItem: () => {
      throw new Error("denied");
    },
    setItem: () => {
      throw new Error("quota");
    },
  };
  expect(readJSON("k", 7, broken)).toBe(7);
  expect(() => writeJSON("k", 1, broken)).not.toThrow();
  expect(readChoice("k", ["a"], "a", broken)).toBe("a");
});

test("choices are validated against the allowed list", () => {
  localStorage.setItem("kkt:density", "huge");
  expect(readChoice("kkt:density", ["comfortable", "compact"], "comfortable")).toBe("comfortable");
  localStorage.setItem("kkt:density", "compact");
  expect(readChoice("kkt:density", ["comfortable", "compact"], "comfortable")).toBe("compact");
});
