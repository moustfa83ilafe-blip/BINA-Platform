import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import App from "./App";

describe("BINA frontend", () => {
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
