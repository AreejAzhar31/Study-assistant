import { describe, it, expect } from "vitest";
import { cn, formatRelativeDate, initials } from "./utils";

describe("cn", () => {
  it("joins truthy class names with spaces", () => {
    expect(cn("a", "b", "c")).toBe("a b c");
  });

  it("filters out falsy values", () => {
    expect(cn("a", false, null, undefined, "b")).toBe("a b");
  });

  it("returns empty string when nothing is truthy", () => {
    expect(cn(false, null, undefined)).toBe("");
  });
});

describe("initials", () => {
  it("returns the first letter of the first two words, uppercased", () => {
    expect(initials("amina raza")).toBe("AR");
  });

  it("handles a single-word name", () => {
    expect(initials("amina")).toBe("A");
  });

  it("ignores extra words beyond the first two", () => {
    expect(initials("amina bibi raza")).toBe("AB");
  });
});

describe("formatRelativeDate", () => {
  it('returns "just now" for the current moment', () => {
    expect(formatRelativeDate(new Date().toISOString())).toBe("just now");
  });

  it("returns minutes for recent timestamps", () => {
    const fiveMinAgo = new Date(Date.now() - 5 * 60 * 1000).toISOString();
    expect(formatRelativeDate(fiveMinAgo)).toBe("5m ago");
  });

  it("returns hours for timestamps within a day", () => {
    const threeHoursAgo = new Date(Date.now() - 3 * 60 * 60 * 1000).toISOString();
    expect(formatRelativeDate(threeHoursAgo)).toBe("3h ago");
  });

  it("returns days for timestamps within a week", () => {
    const twoDaysAgo = new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString();
    expect(formatRelativeDate(twoDaysAgo)).toBe("2d ago");
  });
});
