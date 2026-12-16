// AP-V Store: the KKT Constructions monogram, drawn from /app/frontend/public/kkt-monogram.svg (read only).
import { View } from "react-native";
import Svg, {
  Defs,
  G,
  LinearGradient,
  Path,
  Rect,
  Stop,
} from "react-native-svg";

export function Monogram({ size = 120 }: { size?: number }) {
  // In a View so it paints above an absolute-fill background on web as well.
  return (
    <View style={{ width: size, height: size, zIndex: 1 }}>
      <Svg
        width={size}
        height={size}
        viewBox="0 0 160 160"
        accessibilityLabel="KKT Constructions monogram"
      >
        <Defs>
          {/* userSpaceOnUse: an objectBoundingBox gradient paints nothing on the zero-width vertical strokes */}
          <LinearGradient
            id="kktGold"
            gradientUnits="userSpaceOnUse"
            x1="0"
            y1="0"
            x2="160"
            y2="160"
          >
            <Stop offset="0" stopColor="#E8C878" />
            <Stop offset="1" stopColor="#B8903A" />
          </LinearGradient>
        </Defs>
        <Rect width={160} height={160} rx={28} fill="#0B0B0F" />
        <Rect
          x={6}
          y={6}
          width={148}
          height={148}
          rx={23}
          fill="none"
          stroke="url(#kktGold)"
          strokeOpacity={0.45}
          strokeWidth={1.5}
        />
        <G
          fill="none"
          stroke="url(#kktGold)"
          strokeWidth={10}
          strokeLinecap="square"
          strokeLinejoin="miter"
        >
          <Path d="M34 44v72" />
          <Path d="M36 80l34-36" />
          <Path d="M36 80l34 36" />
          <Path d="M76 44v72" />
          <Path d="M78 80l30-36" />
          <Path d="M78 80l30 36" />
        </G>
        <G fill="url(#kktGold)">
          <Rect x={98} y={44} width={36} height={10} />
          <Rect x={111} y={54} width={10} height={62} />
        </G>
        <Rect
          x={34}
          y={128}
          width={100}
          height={2}
          fill="url(#kktGold)"
          fillOpacity={0.6}
        />
      </Svg>
    </View>
  );
}
