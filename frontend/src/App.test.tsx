import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import App from "./App";
import { t } from "./i18n";

describe("BINA frontend", () => {
  it("provides English and French translations for core interface labels", () => {
    expect(t("لوحة التحكم", "en")).toBe("Dashboard");
    expect(t("لوحة التحكم", "fr")).toBe("Tableau de bord");
    expect(t("تسجيل الدخول", "en")).toBe("Sign in");
    expect(t("تسجيل الدخول", "fr")).toBe("Se connecter");
  });

  it("renders the English sign-in screen when English is selected", () => {
    const storage = {
      getItem: vi.fn((key: string) => key === "bina_language" ? "en" : null),
      setItem: vi.fn(),
      removeItem: vi.fn(),
      clear: vi.fn(),
      key: vi.fn(() => null),
      length: 0,
    };
    vi.stubGlobal("sessionStorage", storage);
    const html = renderToStaticMarkup(React.createElement(App));
    expect(html).toContain("Welcome Back");
    expect(html).toContain("Organization Code");
    expect(html).toContain("Sign in");
    expect(html).toContain('dir="ltr"');
    vi.unstubAllGlobals();
  });

  it("renders the Arabic sign-in screen without requiring browser storage", () => {
    const storage = {
      getItem: vi.fn(() => null),
      setItem: vi.fn(),
      removeItem: vi.fn(),
      clear: vi.fn(),
      key: vi.fn(() => null),
      length: 0,
    };
    vi.stubGlobal("sessionStorage", storage);

    const html = renderToStaticMarkup(React.createElement(App));

    expect(html).toContain("BINA PLATFORM");
    expect(html).toContain("مرحباً بعودتك");
    expect(html).toContain("رمز المؤسسة");
    expect(html).toContain("البريد الإلكتروني");
    expect(html).toContain("كلمة المرور");
    expect(html).toContain("تسجيل الدخول");

    vi.unstubAllGlobals();
  });
});
