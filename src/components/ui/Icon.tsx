import type { LucideIcon, LucideProps } from 'lucide-react';
import {
  AlertTriangle,
  AreaChart,
  Atom,
  Award,
  BookOpen,
  Brain,
  Brush,
  Calculator,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Code2,
  Compass,
  Cpu,
  Dna,
  Download,
  Flag,
  Flame,
  FlaskConical,
  Gamepad2,
  Globe,
  GraduationCap,
  HeartPulse,
  HelpCircle,
  Home,
  Landmark,
  Lightbulb,
  Lock,
  LogOut,
  Menu,
  MessageSquare,
  Minimize,
  Music,
  Palette,
  PenTool,
  Play,
  Plus,
  RefreshCw,
  Rocket,
  Search,
  Settings,
  Shield,
  Sparkles,
  Star,
  Trophy,
  Unlock,
  User,
  Users,
  Wrench,
  X,
} from 'lucide-react';

export const ICON_REGISTRY = {
  AlertTriangle,
  AreaChart,
  Atom,
  Award,
  BookOpen,
  Brain,
  Brush,
  Calculator,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Code2,
  Compass,
  Cpu,
  Dna,
  Download,
  Flag,
  Flame,
  FlaskConical,
  Gamepad2,
  Globe,
  GraduationCap,
  HeartPulse,
  HelpCircle,
  Home,
  Landmark,
  Lightbulb,
  Lock,
  LogOut,
  Menu,
  MessageSquare,
  Minimize,
  Music,
  Palette,
  PenTool,
  Play,
  Plus,
  RefreshCw,
  Rocket,
  Search,
  Settings,
  Shield,
  Sparkles,
  Star,
  Trophy,
  Unlock,
  User,
  Users,
  Wrench,
  X,
} satisfies Record<string, LucideIcon>;

export type IconName = keyof typeof ICON_REGISTRY;
export type IconSize = 'sm' | 'md' | 'lg' | 'xl';

const SIZE_MAP: Record<IconSize, number> = {
  sm: 16,
  md: 20,
  lg: 24,
  xl: 28,
};

export interface AppIconProps extends Omit<LucideProps, 'size'> {
  name: IconName | string;
  size?: IconSize | number;
  fallback?: IconName;
}

export function AppIcon({
  name,
  size = 'md',
  strokeWidth = 1.75,
  fallback = 'BookOpen',
  ...props
}: AppIconProps) {
  const IconComponent =
    ICON_REGISTRY[name as IconName] ?? ICON_REGISTRY[fallback];
  const resolvedSize = typeof size === 'number' ? size : SIZE_MAP[size];

  return (
    <IconComponent
      size={resolvedSize}
      strokeWidth={strokeWidth}
      {...props}
    />
  );
}

export default AppIcon;
