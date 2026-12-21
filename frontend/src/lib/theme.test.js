import { toast } from "sonner";
import api, { tokens } from "./api";
import { setTheme } from "./theme";

jest.mock("sonner", () => ({ toast: { warning: jest.fn() } }));
jest.mock("./api", () => {
  const t = { access: null, csrf: null };
  return { __esModule: true, default: { patch: jest.fn() }, tokens: t };
});

const flush = () => new Promise((r) => setTimeout(r, 0));

beforeEach(() => {
  jest.clearAllMocks();
  tokens.access = null;
  tokens.csrf = null;
});

test("TT1: signed out, a theme switch stays on the device with no save and no toast", async () => {
  setTheme("day");
  await flush();
  expect(localStorage.getItem("kkt:theme")).toBe("day");
  expect(document.documentElement.dataset.theme).toBe("day");
  expect(api.patch).not.toHaveBeenCalled();
  expect(toast.warning).not.toHaveBeenCalled();
});

test("TT1: signed in, the theme is saved to the profile as before", async () => {
  tokens.access = "tok";
  api.patch.mockResolvedValue({ data: {} });
  setTheme("night");
  await flush();
  expect(api.patch).toHaveBeenCalledWith(
    "/auth/me/preferences",
    { theme: "night" },
    { unversioned: true },
  );
  expect(toast.warning).not.toHaveBeenCalled();
});

test("TT1: signed in and the save fails, the retry toast still shows", async () => {
  tokens.csrf = "c";
  api.patch.mockRejectedValue({ response: { status: 500 } });
  setTheme("day");
  await flush();
  expect(toast.warning).toHaveBeenCalledWith("Theme not saved — will retry", { id: "theme-save" });
});
