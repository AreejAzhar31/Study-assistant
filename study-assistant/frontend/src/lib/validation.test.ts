import { describe, it, expect } from "vitest";
import { loginSchema, registerSchema, forgotPasswordSchema } from "./validation";

describe("loginSchema", () => {
  it("accepts a valid email and non-empty password", () => {
    const result = loginSchema.safeParse({ email: "a@example.com", password: "x" });
    expect(result.success).toBe(true);
  });

  it("rejects an invalid email", () => {
    const result = loginSchema.safeParse({ email: "not-an-email", password: "x" });
    expect(result.success).toBe(false);
  });

  it("rejects an empty password", () => {
    const result = loginSchema.safeParse({ email: "a@example.com", password: "" });
    expect(result.success).toBe(false);
  });
});

describe("registerSchema", () => {
  const validBase = {
    name: "Amina Raza",
    email: "amina@example.com",
    password: "ValidPass1",
    confirmPassword: "ValidPass1",
    agreeToTerms: true,
  };

  it("accepts fully valid input", () => {
    expect(registerSchema.safeParse(validBase).success).toBe(true);
  });

  it("rejects a name under 2 characters", () => {
    const result = registerSchema.safeParse({ ...validBase, name: "A" });
    expect(result.success).toBe(false);
  });

  it("rejects a password missing an uppercase letter", () => {
    const result = registerSchema.safeParse({ ...validBase, password: "validpass1", confirmPassword: "validpass1" });
    expect(result.success).toBe(false);
  });

  it("rejects a password missing a number", () => {
    const result = registerSchema.safeParse({ ...validBase, password: "ValidPassword", confirmPassword: "ValidPassword" });
    expect(result.success).toBe(false);
  });

  it("rejects mismatched passwords", () => {
    const result = registerSchema.safeParse({ ...validBase, confirmPassword: "SomethingElse1" });
    expect(result.success).toBe(false);
  });

  it("rejects when terms are not agreed to", () => {
    const result = registerSchema.safeParse({ ...validBase, agreeToTerms: false });
    expect(result.success).toBe(false);
  });
});

describe("forgotPasswordSchema", () => {
  it("accepts a valid email", () => {
    expect(forgotPasswordSchema.safeParse({ email: "a@example.com" }).success).toBe(true);
  });

  it("rejects a missing email", () => {
    expect(forgotPasswordSchema.safeParse({ email: "" }).success).toBe(false);
  });
});
