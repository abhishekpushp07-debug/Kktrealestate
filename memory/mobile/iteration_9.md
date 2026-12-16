# Iteration 9: AP-UI5 Liquid Satin Glass + Reference 2 (visual only)
- Material system: src/ui/liquid/ (tokens.ts, Skin.tsx = LiquidSkin, LiquidSwitch.tsx, LensTab.tsx, ElasticThread.tsx).
- GlassSheen (src/motion.tsx) renders LiquidSkin in every theme; takes radius + accent props (pass the pane's borderRadius).
- Themes: ThemePref adds "pearl"; useTheme() returns variant glass|night|pearl; flipNight() = Night <-> last day theme.
- Home pull cord replaced by LiquidSwitch testID home-theme-switch; Settings also has settings-theme-switch.
- Backgrounds: assets/liquid/silk_{navy,night,pearl}.webp + brushed.png; LiquidBackground drift 16 s, sweep 14 s (off when calm).
- Danger: settings swipe tile restyled (onBegin/onFinalize visual only; 85% rule unchanged); Button danger = red glass.
- Web gotcha: absolutely positioned glass layers paint over non-positioned TextInputs on react-native-web -> give inputs position: "relative".
- Web gotcha: SVG gradient ids must be unique per instance (nextId) or hidden-screen ids break gradients.
- Proof + report: mobile/qa/apui5/README.md (contrast 0 below in 3 themes, tie-out 0 diff, bundle +54 KB, motion on web).
