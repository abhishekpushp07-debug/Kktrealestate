// AP-V: two app variants from one codebase. app.json stays the Private ("Hindu") base, unchanged; this file
// only swaps the store-facing identity when EXPO_PUBLIC_APP_VARIANT=store. The app reads the same variable in
// src/config.ts (VARIANT). The Store build is made from a fork whose .env sets EXPO_PUBLIC_APP_VARIANT=store.
module.exports = ({ config }) => {
  if (process.env.EXPO_PUBLIC_APP_VARIANT !== "store") return config; // Private: in.bharat.hindu, as before

  const navy = "#0B1030";
  return {
    ...config,
    name: "KKT Owner",
    slug: "kkt-owner",
    icon: "./assets/store/icon.png",
    android: {
      ...config.android,
      package: "com.kkt.owner",
      adaptiveIcon: {
        foregroundImage: "./assets/store/adaptive-icon.png",
        backgroundColor: "#0B0B0F",
      },
    },
    web: { ...config.web, favicon: "./assets/store/icon.png" },
    plugins: (config.plugins ?? []).map((p) =>
      Array.isArray(p) && p[0] === "expo-splash-screen"
        ? [p[0], { ...p[1], image: "./assets/store/splash.png", backgroundColor: navy }]
        : p,
    ),
  };
};
