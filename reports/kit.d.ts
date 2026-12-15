// Props of the components exported by @devin/ds-kit (and in scope in an artifact body).
// Generated from the ds types; read-only. Dom is the standard HTML/SVG attributes (className,
// style, onClick, aria-*, ...); a component passes them to the element it renders.
// In a bundled React app, import these from "@devin/ds-kit" and import
// "@devin/ds-kit/styles.css" once; render with your own React root, inside TooltipProvider.
// In an artifact body nothing is imported: these, React, useState, useMemo, useEffect, useRef,
// render(node), and data (when data_path is given) are in scope.
import type * as React from "react";
type Dom = React.AllHTMLAttributes<HTMLElement> & React.SVGProps<SVGElement>;
export declare function TooltipProvider(props: { children: React.ReactNode; delayDuration?: number; closeDelayDuration?: number; skipDelayDuration?: number; }): React.ReactElement;
export declare function setTheme(theme: "light" | "dark"): void;
export declare function useTheme(): "light" | "dark";
export declare const chartColors: string[];
export declare const Recharts: Record<string, any>;

export declare function Card(props: {
} & Dom): React.ReactElement;

export declare function CardContent(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, {}> | undefined;
} & Dom): React.ReactElement;

export declare function CardBody(props: {
  children: React.ReactNode;
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function Text(props: {
  /** Render as a different element */
  as?: React.ElementType | undefined;
  size?: 20 | 10 | 11 | 14 | 13 | 12 | 15 | 17;
  weight?: "medium" | "regular" | "semibold";
} & Omit<Dom, "as" | "size">): React.ReactElement;

export declare function Button(props: {
  variant?: "primary-accent" | "primary" | "destructive" | "destructive-muted" | "secondary" | "ghost" | "ghost-tight" | "accent-tight" | "accent-muted" | "warning" | "warning-muted";
  size?: "sm" | "md" | "lg";
  shape?: "square" | "rounded";
} & Omit<Dom, "size" | "shape">): React.ReactElement;

export declare function IconButton(props: {
  variant?: "primary-accent" | "primary" | "destructive" | "destructive-muted" | "secondary" | "ghost" | "ghost-tight" | "warning" | "warning-muted" | "ghost-quiet";
  /** Sizes below 24x24 are only acceptable when one of the WCAG 2.2 SC */
  size?: "sm" | "md" | "lg" | "xs";
  shape?: "circle" | "square" | "nobg";
} & Omit<Dom, "size" | "shape">): React.ReactElement;

export declare function Badge(props: {
  variant?: "destructive" | "warning" | "default" | "blue" | "orange" | "purple" | "success" | "warning-solid";
  size?: "sm" | "md";
  rounded?: boolean | null | undefined;
} & Omit<Dom, "size">): React.ReactElement;

export declare function Chip(props: {
  children?: React.ReactNode;
  icon?: React.ReactNode;
  className?: string | undefined;
  variant?: "filter" | "default" | "minimal";
  /** Pill (`rounded-full`) vs square (`rounded-[6px]`) corners. Defaults per */
  rounded?: boolean | undefined;
  as?: "a" | "button" | "span";
} & Omit<Dom, "children" | "className" | "as">): React.ReactElement;

export declare function MonoChip(props: {
  variant?: "code" | "link";
  unfilled?: boolean | null | undefined;
  children: ((string | number | bigint | boolean | React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | Iterable<React.ReactNode> | React.ReactPortal | Promise<AwaitedReactNode>) & (string | number | bigint | boolean | React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | Iterable<React.ReactNode> | React.ReactPortal | Promise<AwaitedReactNode> | Iterable<ReactI18NextChildren>)) | null | undefined;
  className?: string | undefined;
  as?: "code" | "span";
} & Omit<Dom, "children" | "className" | "as">): React.ReactElement;

export declare function ProgressBar(props: {
  "aria-label"?: string | undefined;
  "aria-labelledby"?: string | undefined;
  /** A number between 0 and 100 representing the completion percentage. */
  value: number;
} & Omit<Dom, "aria-label" | "aria-labelledby" | "value">): React.ReactElement;

export declare function BannerCard(props: {
  /** Icon displayed next to the title */
  icon?: React.ReactNode;
  /** Bold title text */
  title?: React.ReactNode;
  /** Optional description text below the title */
  children?: React.ReactNode;
  /** Optional action buttons; `actionsPlacement` controls where they render */
  actions?: React.ReactNode;
  /** Keep the title and description on one line each, truncating instead of wrapping */
  inline?: boolean | undefined;
  /** Use a 13px title, 16px icon, and tighter vertical padding (40px single-line height) */
  compact?: boolean | undefined;
  /** Block content (e.g. illustrations) rendered below the description, above the actions */
  media?: React.ReactNode;
  /** Where `actions` render. `"below"` (default): on their own left-aligned row below the text. */
  actionsPlacement?: "trailing" | "below" | "below-end";
  /** Additional CSS classes */
  className?: string | undefined;
  /** Optional ARIA role (e.g. `"alert"` or `"status"`). */
  role?: React.AriaRole | undefined;
  "data-testid"?: string | undefined;
  variant: "error" | "warning" | "info";
  /** Static `snake_case` surface name for unexpected runtime failures, or `false` for expected states. See {@link VisitErrorSurface}. */
  visitError?: VisitErrorSurface | undefined;
} & Omit<Dom, "title" | "children" | "media" | "className" | "role">): React.ReactElement;

export declare function CodeBlock(props: {
  /** Additional class names */
  className?: string | undefined;
  /** The code string to display */
  code: string;
} & Omit<Dom, "className">): React.ReactElement;

export declare function Blockquote(props: {
} & Dom): React.ReactElement;

export declare function ActionsToolbar(props: {
  className?: string | undefined;
  /** `"floating"` (default): absolutely positioned overlay; hosts position it */
  placement?: "inline" | "floating";
} & Omit<Dom, "className">): React.ReactElement;

export declare function ActionsToolbarButton(props: {
  onClick?: React.MouseEventHandler<HTMLButtonElement> | undefined;
  disabled?: boolean | undefined;
  /** Tooltip label. When provided, wraps the button in a Tooltip. */
  tooltip?: string | undefined;
  /** Render a vertical separator before this action. */
  separatorBefore?: boolean | undefined;
} & Omit<Dom, "onClick" | "disabled">): React.ReactElement;

export declare function CopyIconButton(props: {
  value: string | (() => string);
  tooltip?: string | undefined;
} & Omit<Dom, "value">): React.ReactElement;

export declare function ExternalLink(props: {
  /** Text to show before the link (e.g., "@") */
  prefix?: string | undefined;
  children: React.ReactNode;
} & Omit<Dom, "prefix" | "children">): React.ReactElement;

export declare function CheckboxStatus(props: {
  /** CSS class applied to the element, or a function that */
  className?: string | ((state: CheckboxRootState) => string | undefined) | undefined;
  /** Whether the component should ignore user interaction. */
  disabled?: boolean | undefined;
  size?: "sm" | "md" | "xs";
  /** Whether the checkbox is currently ticked. */
  checked?: boolean | undefined;
  /** Whether the checkbox is in a mixed state: neither ticked, nor unticked. */
  indeterminate?: boolean | undefined;
  round?: boolean | null | undefined;
  "aria-label": string;
  "aria-hidden"?: boolean | undefined;
} & Omit<Dom, "className" | "disabled" | "size" | "checked" | "aria-label" | "aria-hidden">): React.ReactElement;

export declare function ColorDot(props: {
  /** CSS color. A caller whose color is a `bg-*` class passes it in `className`. */
  color?: string | null | undefined;
  /** Ring with no fill, for an entry that stands for "none". */
  hollow?: boolean | undefined;
  className?: string | undefined;
} & Omit<Dom, "color" | "className">): React.ReactElement;

export declare function ArtifactLinkChip(props: {
  label: string;
  kind: "image" | "file" | "recording" | "pr" | "preview";
  /** The PR's state, for `kind="pr"`; ignored for other kinds. */
  prState?: "open" | "closed" | "draft" | "queued" | "merged";
  /** The site, for `kind="preview"`: its favicon stands in for the square */
  host?: string | undefined;
} & Omit<Dom, "label" | "kind">): React.ReactElement;

export declare function ScrollArea(props: {
  /** Fades overflowing edges with a CSS mask instead of gradient overlays. */
  mask?: boolean | undefined;
  orientation?: "horizontal" | "vertical" | "both";
  viewportClassName?: string | undefined;
} & Omit<Dom, "mask" | "orientation">): React.ReactElement;

export declare function ScrollAreaContent(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, ScrollAreaContentState> | undefined;
} & Dom): React.ReactElement;

export declare function Input(props: {
  /** The default value of the input. Use when uncontrolled. */
  defaultValue?: string | number | readonly string[] | undefined;
  /** The value of the input. Use when controlled. */
  value?: string | number | readonly string[] | undefined;
  /** Callback fired when the `value` changes. Use when controlled. */
  onValueChange?: ((value: string) => void) | undefined;
  /** `ghost` renders chromeless at rest for read-mostly fields (value shown among non-editable text, editing secondary); never the default for input-first fields. */
  variant?: "form" | "ghost" | "default";
} & Omit<Dom, "defaultValue" | "value">): React.ReactElement;

export declare function Textarea(props: {
  onChange?: React.ChangeEventHandler<HTMLTextAreaElement, HTMLTextAreaElement> | undefined;
  className?: string | undefined;
  /** `ghost` renders chromeless at rest for read-mostly fields (value shown among non-editable text, editing secondary); never the default for input-first fields. */
  variant?: "form" | "ghost" | "default";
} & Omit<Dom, "onChange" | "className">): React.ReactElement;

export declare function Switch(props: {
  /** Whether the switch is initially active. */
  defaultChecked?: boolean | undefined;
  size?: "sm" | "md" | "xs";
  /** Whether the switch is currently active. */
  checked?: boolean | undefined;
  /** Event handler called when the switch is activated or deactivated. */
  onCheckedChange?: ((checked: boolean) => void) | undefined;
} & Omit<Dom, "defaultChecked" | "size" | "checked">): React.ReactElement;

export declare function SimpleCombobox(props: {
  /** The currently selected value; null selects nothing (shows the placeholder) */
  value?: string | null | undefined;
  /** Callback when the value changes */
  onValueChange?: ((value: string | null) => void) | undefined;
  /** Whether the combobox is disabled */
  disabled?: boolean | undefined;
  /** The list of options to render */
  options: SimpleComboboxOption[];
  /** Placeholder text when no value is selected */
  placeholder?: string | undefined;
  /** Placeholder text for the search input */
  searchPlaceholder?: string | undefined;
  /** Message when no results match the search */
  emptyMessage?: string | undefined;
} & Omit<Dom, "value" | "disabled" | "placeholder">): React.ReactElement;

export declare function Menu(props: {
  /** Whether the menu is currently open. */
  open?: boolean | undefined;
  /** Whether the menu is initially open. */
  defaultOpen?: boolean | undefined;
  /** Event handler called when the menu is opened or closed. */
  onOpenChange?: ((open: boolean) => void) | undefined;
} & Omit<Dom, "open">): React.ReactElement;

export declare function MenuTrigger(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, MenuTriggerState> | undefined;
  /** Whether the component should ignore user interaction. */
  disabled?: boolean | undefined;
} & Omit<Dom, "disabled">): React.ReactElement;

export declare function MenuContent(props: {
  children: React.ReactNode;
  align?: "start" | "end" | "center";
  /** Preferred side of the trigger (default: "bottom" for root menus, "right" for submenus) */
  side?: "left" | "right" | "top" | "bottom";
} & Omit<Dom, "children">): React.ReactElement;

export declare function MenuItem(props: {
  /** Whether the component should ignore user interaction. */
  disabled?: boolean | undefined;
  /** Visual style variant. Use "destructive" for dangerous actions like delete. */
  variant?: "destructive" | "default";
  /** Whether to close the menu when the item is clicked. */
  closeOnClick?: boolean | undefined;
} & Omit<Dom, "disabled">): React.ReactElement;

export declare function MenuSeparator(props: {
} & Dom): React.ReactElement;

export declare function MenuItemIcon(props: {
  className?: string | undefined;
  children: React.ReactNode;
} & Omit<Dom, "className" | "children">): React.ReactElement;

export declare function MenuItemText(props: {
  children: React.ReactNode;
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function MenuItemTooltip(props: {
  content: React.ReactNode;
  children: React.ReactElement<unknown, string | React.JSXElementConstructor<any>>;
  side?: "left" | "right" | "top" | "bottom";
  sideOffset?: number | undefined;
  align?: "start" | "end" | "center";
  alignOffset?: number | undefined;
  collisionAvoidance?: CollisionAvoidance | undefined;
  /** Tooltip popup classes, e.g. `max-w-[300px]` for long content. */
  className?: string | undefined;
  /** Drive the tooltip from hover only, ignoring focus. Base UI closes a */
  hoverOnly?: boolean | undefined;
} & Omit<Dom, "content" | "children" | "className">): React.ReactElement;

export declare function MenuGroup(props: {
  children: React.ReactNode;
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function MenuGroupLabel(props: {
  children: React.ReactNode;
} & Omit<Dom, "children">): React.ReactElement;

export declare function MenuCheckboxItem(props: {
  children: React.ReactNode;
  className?: string | undefined;
  checked?: boolean | undefined;
  onCheckedChange?: ((checked: boolean) => void) | undefined;
  disabled?: boolean | undefined;
  closeOnClick?: boolean | undefined;
  /** Indicator style: "check" shows a checkmark (default), "switch" shows a toggle switch, "checkbox" shows a checkbox square */
  indicator?: "switch" | "checkbox" | "check";
  /** Which side the indicator renders on; defaults to left for checkbox */
  checkSide?: "left" | "right";
  /** With `indicator="checkbox"` and `checked` false: the row stands for */
  indeterminate?: boolean | undefined;
  /** The Base UI checkbox item and its indicator to render on; */
  part?: React.ForwardRefExoticComponent<Omit<MenuCheckboxItemProps, "ref"> & React.RefAttributes<HTMLElement>> | undefined;
  indicatorPart?: React.ForwardRefExoticComponent<Omit<MenuCheckboxItemIndicatorProps, "ref"> & React.RefAttributes<HTMLSpanElement>> | undefined;
} & Omit<Dom, "children" | "className" | "checked" | "disabled" | "part">): React.ReactElement;

export declare function MenuRadioGroup(props: {
  children: React.ReactNode;
  value?: string | undefined;
  onValueChange?: ((value: string) => void) | undefined;
  className?: string | undefined;
  /** Which side the checkmark renders on for every item in the group. Defaults */
  checkSide?: "left" | "right";
  /** The Base UI radio group to render on; `ContextMenuRadioGroup` passes */
  part?: React.NamedExoticComponent<Omit<MenuRadioGroupProps, "ref"> & React.RefAttributes<HTMLDivElement>> | undefined;
} & Omit<Dom, "children" | "value" | "className" | "part">): React.ReactElement;

export declare function MenuRadioItem(props: {
  /** Overrides the text label to use when the item is matched during keyboard text navigation. */
  label?: string | undefined;
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, MenuRadioItemState> | undefined;
  /** Whether the component should ignore user interaction. */
  disabled?: boolean | undefined;
  /** Whether the component renders a native `<button>` element when replacing it */
  nativeButton?: boolean | undefined;
  /** Whether to close the menu when the item is clicked. */
  closeOnClick?: boolean | undefined;
  value: string;
  trailing?: React.ReactNode;
  /** Secondary text right-aligned just before the checkmark, e.g. "default". */
  hint?: React.ReactNode;
  /** An action that takes the checkmark's place while the row is hovered or */
  hoverAction?: React.ReactNode;
  /** The Base UI radio item and its indicator to render on; */
  part?: React.ForwardRefExoticComponent<Omit<MenuRadioItemProps, "ref"> & React.RefAttributes<HTMLElement>> | undefined;
  indicatorPart?: React.ForwardRefExoticComponent<Omit<MenuRadioItemIndicatorProps, "ref"> & React.RefAttributes<HTMLSpanElement>> | undefined;
} & Omit<Dom, "label" | "disabled" | "value" | "part">): React.ReactElement;

export declare function MenuRadioTabs(props: {
  children: React.ReactNode;
  value?: string | undefined;
  onValueChange?: ((value: string) => void) | undefined;
  className?: string | undefined;
} & Omit<Dom, "children" | "value" | "className">): React.ReactElement;

export declare function MenuRadioTab(props: {
  children: React.ReactNode;
  value: string;
  className?: string | undefined;
  disabled?: boolean | undefined;
} & Omit<Dom, "children" | "value" | "className" | "disabled">): React.ReactElement;

export declare function Submenu(props: {
  /** Whether the menu is currently open. */
  open?: boolean | undefined;
  /** Whether the menu is initially open. */
  defaultOpen?: boolean | undefined;
  /** The event details are absent when the submenu closes itself, e.g. the */
  onOpenChange?: ((open: boolean) => void) | undefined;
} & Omit<Dom, "open">): React.ReactElement;

export declare function SubmenuTrigger(props: {
  children: React.ReactNode;
  /** Currently selected value, shown right-aligned in secondary text. */
  value?: React.ReactNode;
  /** Disable the trigger so the submenu cannot be opened. */
  disabled?: boolean | undefined;
  /** Whether hovering the trigger opens the submenu (default true). */
  openOnHover?: boolean | undefined;
} & Omit<Dom, "children" | "value" | "disabled">): React.ReactElement;

export declare function SimpleSelect(props: {
  /** The currently selected value; pass `null` for a controlled empty selection */
  value?: string | null | undefined;
  onValueChange?: ((value: string) => void) | undefined;
  /** Whether the select is disabled */
  disabled?: boolean | undefined;
  /** The list of options to render */
  options: SimpleSelectOption[];
  /** Placeholder text when no value is selected */
  placeholder?: string | undefined;
} & Omit<Dom, "value" | "disabled" | "placeholder">): React.ReactElement;

export declare function Tooltip(props: {
  content: React.ReactNode;
  align?: "start" | "end" | "center";
  side?: "left" | "right" | "top" | "bottom";
  delayDuration?: number | undefined;
} & Omit<Dom, "content">): React.ReactElement;

export declare function Dialog(props: {
  /** Whether the dialog is currently open. */
  open?: boolean | undefined;
  /** Whether the dialog is initially open. */
  defaultOpen?: boolean | undefined;
  /** Event handler called when the dialog is opened or closed. */
  onOpenChange?: ((open: boolean) => void) | undefined;
  forceResponse?: boolean | undefined;
} & Omit<Dom, "open">): React.ReactElement;

export declare function DialogTrigger(props: {
  disabled?: boolean | undefined;
} & Omit<Dom, "disabled">): React.ReactElement;

export declare function DialogContent(props: {
  children: React.ReactNode;
  className?: string | undefined;
  size?: "sm" | "md" | "lg" | "xl" | "2xl" | "3xl" | "4xl";
} & Omit<Dom, "children" | "className" | "size">): React.ReactElement;

export declare function DialogHeader(props: {
  children: React.ReactNode;
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function DialogTitle(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, DialogTitleState> | undefined;
} & Dom): React.ReactElement;

export declare function DialogDescription(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, DialogDescriptionState> | undefined;
} & Dom): React.ReactElement;

export declare function DialogBody(props: {
} & Dom): React.ReactElement;

export declare function DialogFooter(props: {
  children: React.ReactNode;
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function DialogClose(props: {
} & Dom): React.ReactElement;

export declare function Sheet(props: {
  /** Whether the dialog is currently open. */
  open?: boolean | undefined;
  /** Whether the dialog is initially open. */
  defaultOpen?: boolean | undefined;
  /** Event handler called when the dialog is opened or closed. */
  onOpenChange?: ((open: boolean) => void) | undefined;
} & Omit<Dom, "open">): React.ReactElement;

export declare function SheetTrigger(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, DialogTriggerState> | undefined;
  disabled?: boolean | undefined;
} & Omit<Dom, "disabled">): React.ReactElement;

export declare function SheetContent(props: {
  /** CSS class applied to the element, or a function that */
  className?: string | (((state: DialogPopupState) => string | undefined) & string) | undefined;
  /** Which side the sheet slides in from. */
  side?: "left" | "right" | "top" | "bottom";
  /** Background shared by the sheet and its SheetBar. */
  surface?: "page" | "elevated";
  /** Whether to show the close button. */
  canClose?: boolean | undefined;
  /** Default width in pixels. Only applies to left/right sides. */
  defaultWidth?: number | undefined;
  /** Whether a left/right sheet can be resized from its inner edge. */
  resizable?: boolean | undefined;
  /** Minimum width in pixels while resizing. */
  minWidth?: number | undefined;
  /** Maximum width in pixels while resizing. */
  maxWidth?: number | undefined;
} & Omit<Dom, "className">): React.ReactElement;

export declare function SheetBar(props: {
  canClose?: boolean | undefined;
  closeLabel?: string | undefined;
} & Dom): React.ReactElement;

export declare function SheetActions(props: {
} & Dom): React.ReactElement;

export declare function SheetHeader(props: {
  hasPadding?: boolean | undefined;
} & Dom): React.ReactElement;

export declare function SheetTitle(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, DialogTitleState> | undefined;
} & Dom): React.ReactElement;

export declare function SheetDescription(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, DialogDescriptionState> | undefined;
} & Dom): React.ReactElement;

export declare function SheetBody(props: {
  scrollable?: boolean | undefined;
} & Dom): React.ReactElement;

export declare function SheetClose(props: {
  /** Allows you to replace the component's HTML element */
  render?: React.ReactElement<unknown, string | React.JSXElementConstructor<any>> | ComponentRenderFn<HTMLProps, DialogCloseState> | undefined;
} & Dom): React.ReactElement;

export declare function AvatarRoot(props: {
} & Dom): React.ReactElement;

export declare function AvatarImage(props: {
} & Dom): React.ReactElement;

export declare function AvatarFallback(props: {
} & Dom): React.ReactElement;

export declare function TabsRoot(props: {
  /** The default value. Use when the component is not controlled. */
  defaultValue?: any;
  /** The value of the currently active `Tab`. Use when the component is controlled. */
  value?: any;
  /** Callback invoked when new value is being set. */
  onValueChange?: ((value: TabsTab.Value) => void) | undefined;
} & Omit<Dom, "defaultValue" | "value">): React.ReactElement;

export declare function TabsList(props: {
  /** Pill-shaped tabs with fully rounded corners. */
  rounded?: boolean | undefined;
} & Dom): React.ReactElement;

export declare function Tab(props: {
  /** The value of the Tab. */
  value: any;
} & Omit<Dom, "value">): React.ReactElement;

export declare function TabsPanel(props: {
  /** The value of the TabPanel. It will be shown when the Tab with the corresponding value is active. */
  value: any;
  /** Whether to keep the HTML element in the DOM while the panel is hidden. */
  keepMounted?: boolean | undefined;
} & Omit<Dom, "value">): React.ReactElement;

export declare function CollapsibleRoot(props: {
  /** Whether the collapsible panel is currently open. */
  open?: boolean | undefined;
  /** Whether the collapsible panel is initially open. */
  defaultOpen?: boolean | undefined;
  /** Event handler called when the panel is opened or closed. */
  onOpenChange?: ((open: boolean) => void) | undefined;
} & Omit<Dom, "open">): React.ReactElement;

export declare function CollapsibleTrigger(props: {
  /** Show caret icon (default: true) */
  showCaret?: boolean | undefined;
  /** Position caret left or right of children (default: "right") */
  caretPosition?: "left" | "right";
} & Dom): React.ReactElement;

export declare function CollapsiblePanel(props: {
  /** Whether to keep the element in the DOM while the panel is hidden. */
  keepMounted?: boolean | undefined;
} & Dom): React.ReactElement;

export declare function SegmentedControl(props: {
  value: string;
  onValueChange?: ((value: string) => void) | undefined;
  /** Whether the toggle group should ignore user interaction. */
  disabled?: boolean | undefined;
  /** `rectangle` uses subtle rounded corners, `rounded` is fully pill-shaped. */
  variant?: "rounded" | "rectangle";
  /** Item height and padding. */
  size?: "small" | "compact" | "medium" | "large";
} & Omit<Dom, "value" | "disabled" | "size">): React.ReactElement;

export declare function SegmentedControlItem(props: {
  /** A unique string that identifies the toggle when used */
  value?: string | undefined;
} & Omit<Dom, "value">): React.ReactElement;

export declare function ChartContainer(props: {
  config: ChartConfig;
  children: React.ReactElement<unknown, string | React.JSXElementConstructor<any>>;
} & Omit<Dom, "children">): React.ReactElement;

export declare function ChartLegend(props: {
  /** Renders the content of the legend. */
  content?: ContentType | undefined;
  /** Horizontal alignment of the whole Legend container: */
  align?: "center" | "left" | "right";
  /** The alignment of the whole Legend container: */
  verticalAlign?: "top" | "bottom" | "middle";
  /** The layout of legend items inside the legend container. */
  layout?: "horizontal" | "vertical";
} & Omit<Dom, "content">): React.ReactElement;

export declare function ChartLegendContent(props: {
  payload?: readonly LegendPayload[] | undefined;
  className?: string | undefined;
} & Omit<Dom, "className">): React.ReactElement;

export declare function ChartTooltip(props: {
  /** Renders the content of the tooltip. */
  content?: ContentType<ValueType, NameType> | undefined;
  /** Function to customize the value in the tooltip. */
  formatter?: (Formatter<ValueType, NameType> & ((value: ValueType, name: NameType, item: TooltipPayloadEntry, index: number, payload: TooltipPayload) => React.ReactNode | [React.ReactNode, React.ReactNode])) | undefined;
  /** The formatter function of label in tooltip. */
  labelFormatter?: (((label: React.ReactNode, payload: readonly Payload<ValueType, NameType>[]) => React.ReactNode) & ((label: any, payload: TooltipPayload) => React.ReactNode)) | undefined;
  /** Defines whether the tooltip is reacting to the current data point, */
  shared?: boolean | undefined;
} & Omit<Dom, "content">): React.ReactElement;

export declare function ChartTooltipContent(props: {
  active?: boolean | undefined;
  className?: string | undefined;
  label?: string | number | undefined;
  payload?: TooltipPayload | undefined;
  labelFormatter?: (((label: React.ReactNode, payload: readonly Payload<ValueType, NameType>[]) => React.ReactNode) & ((label: any, payload: TooltipPayload) => React.ReactNode)) | undefined;
  hideLabel?: boolean | undefined;
} & Omit<Dom, "className" | "label">): React.ReactElement;

export declare function ChartGrid(props: {
  /** If set false, no horizontal grid lines will be drawn. */
  horizontal?: GridLineType | undefined;
  /** If set false, no vertical grid lines will be drawn. */
  vertical?: GridLineType | undefined;
} & Dom): React.ReactElement;

export declare function ChartXAxis(props: {
  /** Defines a single label for the whole axis. */
  label?: ImplicitLabelType | undefined;
  /** The orientation of axis */
  orientation?: "top" | "bottom";
  /** If set true, the axis do not display in the chart. */
  hide?: boolean | undefined;
  /** The type of axis. */
  type?: "number" | "auto" | "category";
  /** The data that you provide via the `data` prop is an array of objects. */
  dataKey?: string | number | ((obj: unknown) => unknown) | undefined;
  /** Unique ID that represents this XAxis. */
  xAxisId?: string | number | undefined;
  /** Specify the domain of axis when the axis is a number axis. */
  domain?: AxisDomain | undefined;
  /** Ticks can be any type when the axis is the type of category */
  ticks?: readonly AxisTick[] | undefined;
  /** The count of axis ticks. Not used if 'type' is 'category'. */
  tickCount?: number | undefined;
  /** The formatter function of tick. */
  tickFormatter?: ((value: any, index: number) => string) | undefined;
  /** If set 0, all the ticks will be shown. If set preserveStart", "preserveEnd" or "preserveStartEnd", the ticks which is to be shown or hidden will be calculated automatically. */
  interval?: AxisInterval | undefined;
  /** Tick text rotation angle in degrees. */
  angle?: number | undefined;
  /** The unit of data. This option will be used in tooltip. */
  unit?: string | undefined;
  /** Allow the ticks of axis to be decimals or not. */
  allowDecimals?: boolean | undefined;
} & Omit<Dom, "label" | "orientation" | "type">): React.ReactElement;

export declare function ChartYAxis(props: {
  /** What the axis measures, the unit or quantity, written along it. */
  title?: string | undefined;
  /** The orientation of axis. */
  orientation?: "left" | "right";
  /** If set true, the axis do not display in the chart. */
  hide?: boolean | undefined;
  /** The type of axis. */
  type?: "number" | "auto" | "category";
  /** The data that you provide via the `data` prop is an array of objects. */
  dataKey?: string | number | ((obj: unknown) => unknown) | undefined;
  /** Unique ID that represents this YAxis. */
  yAxisId?: string | number | undefined;
  /** Specify the domain of axis when the axis is a number axis. */
  domain?: AxisDomain | undefined;
  /** Ticks can be any type when the axis is the type of category */
  ticks?: readonly AxisTick[] | undefined;
  /** The count of axis ticks. Not used if 'type' is 'category'. */
  tickCount?: number | undefined;
  /** The formatter function of tick. */
  tickFormatter?: ((value: any, index: number) => string) | undefined;
  /** If set 0, all the ticks will be shown. If set "preserveStart", "preserveEnd" or "preserveStartEnd", */
  interval?: AxisInterval | undefined;
  /** Tick text rotation angle in degrees. */
  angle?: number | undefined;
  /** The unit of data. This option will be used in tooltip. */
  unit?: string | undefined;
  /** Allow the ticks of axis to be decimals or not. */
  allowDecimals?: boolean | undefined;
} & Omit<Dom, "title" | "orientation" | "type">): React.ReactElement;

export declare function ChartBar(props: {
  fill?: string | undefined;
  /** Renders one label for each bar. Options: */
  label?: ImplicitLabelListType | undefined;
  /** Hides the whole graphical element when true. */
  hide?: boolean | undefined;
  /** The name of data. */
  name?: string | number | undefined;
  /** The radius of corners. */
  radius?: RectRadius | undefined;
  /** The data that you provide via the `data` prop is an array of objects. */
  dataKey?: string | number | ((obj: unknown) => unknown) | undefined;
  /** The id of XAxis which is corresponding to the data. Required when there are multiple XAxes. */
  xAxisId?: AxisId | undefined;
  /** The id of YAxis which is corresponding to the data. Required when there are multiple YAxes. */
  yAxisId?: AxisId | undefined;
  /** When two Bars have the same axisId and same stackId, then the two Bars are stacked in the chart. */
  stackId?: StackId | undefined;
  /** The width or height of each bar. If the barSize is not specified, the size of bar will be calculated by the barCategoryGap, barGap and the quantity of bar groups. */
  barSize?: string | number | undefined;
} & Omit<Dom, "fill" | "label" | "name" | "radius">): React.ReactElement;

export declare function ChartLine(props: {
  /** Renders one label for each data point. Options: */
  label?: ImplicitLabelListType | undefined;
  /** Hides the whole graphical element when true. */
  hide?: boolean | undefined;
  /** The name of data. */
  name?: string | undefined;
  /** The interpolation type of curve. Allows custom interpolation function. */
  type?: CurveType | undefined;
  /** The stroke color. If `"none"`, no line will be drawn. */
  stroke?: string | undefined;
  /** The pattern of dashes and gaps used to paint the line. */
  strokeDasharray?: string | number | undefined;
  /** The data that you provide via the `data` prop is an array of objects. */
  dataKey?: string | number | ((obj: any) => any) | undefined;
  /** The id of YAxis which is corresponding to the data. Required when there are multiple YAxes. */
  yAxisId?: AxisId | undefined;
  /** Renders a circle element at each data point. Options: */
  dot?: DotType | undefined;
  /** Whether to connect the curve across null points. */
  connectNulls?: boolean | undefined;
} & Omit<Dom, "label" | "name" | "type" | "stroke" | "strokeDasharray">): React.ReactElement;

export declare function ChartArea(props: {
  fill?: string | undefined;
  /** Renders one label for each data point. Options: */
  label?: ImplicitLabelListType | undefined;
  /** Hides the whole graphical element when true. */
  hide?: boolean | undefined;
  /** The name of data. */
  name?: string | undefined;
  /** The interpolation type of curve. Allows custom interpolation function. */
  type?: CurveType | undefined;
  /** The stroke color. If "none", no line will be drawn. */
  stroke?: string | undefined;
  /** The data that you provide via the `data` prop is an array of objects. */
  dataKey: string | number | ((obj: unknown) => unknown);
  /** The id of YAxis which is corresponding to the data. Required when there are multiple YAxes. */
  yAxisId?: AxisId | undefined;
  /** When two Areas have the same axisId and same stackId, then the two Areas are stacked in the chart. */
  stackId?: StackId | undefined;
  /** Renders a circle element at each data point. Options: */
  dot?: DotType | undefined;
  /** Whether to connect the curve across null points. */
  connectNulls?: boolean | undefined;
} & Omit<Dom, "fill" | "label" | "name" | "type" | "stroke">): React.ReactElement;

export declare function ChartPie(props: {
  /** The source data. Each element should be an object. */
  data?: ChartData<any> | undefined;
  /** Renders one label for each pie sector. Options: */
  label?: PieLabel | undefined;
  /** The data that you provide via the `data` prop is an array of objects. */
  dataKey?: string | number | ((obj: any) => any) | undefined;
  /** Name represents each sector in the tooltip, and legend. */
  nameKey?: string | number | ((obj: any) => any) | undefined;
  /** The inner radius of the sectors. */
  innerRadius?: string | number | undefined;
  /** The outer radius of the sectors. */
  outerRadius?: string | number | ((dataPoint: any) => number | string) | undefined;
  /** Angle in degrees from which the chart should start. */
  startAngle?: number | undefined;
  /** Angle, in degrees, at which the chart should end. */
  endAngle?: number | undefined;
  /** The angle between two sectors. */
  paddingAngle?: number | undefined;
  cornerRadius?: string | number | undefined;
  /** If false set, label lines will not be drawn. If true set, label lines will be drawn which have the props calculated internally. */
  labelLine?: PieLabelLine | undefined;
} & Omit<Dom, "data" | "label">): React.ReactElement;

export declare function BarChart(props: {
  /** The source data. Each element should be an object. */
  data?: ChartData<unknown> | undefined;
  /** The layout of chart defines the orientation of axes, graphical items, and tooltip. */
  layout?: "horizontal" | "vertical";
  /** Empty space around the container. */
  margin?: Partial<Margin> | undefined;
  /** The gap between two bar categories, which can be a percent value or a fixed value. */
  barCategoryGap?: string | number | undefined;
  /** The gap between two bars in the same category. */
  barGap?: string | number | undefined;
  /** The type of offset function used to generate the lower and upper values in the series array. */
  stackOffset?: "none" | "sign" | "expand" | "wiggle" | "silhouette" | "positive";
} & Omit<Dom, "data">): React.ReactElement;

export declare function LineChart(props: {
  /** The source data. Each element should be an object. */
  data?: ChartData<unknown> | undefined;
  /** Empty space around the container. */
  margin?: Partial<Margin> | undefined;
} & Omit<Dom, "data">): React.ReactElement;

export declare function AreaChart(props: {
  /** The source data. Each element should be an object. */
  data?: ChartData<unknown> | undefined;
  /** Empty space around the container. */
  margin?: Partial<Margin> | undefined;
  /** The type of offset function used to generate the lower and upper values in the series array. */
  stackOffset?: "none" | "sign" | "expand" | "wiggle" | "silhouette" | "positive";
} & Omit<Dom, "data">): React.ReactElement;

export declare function PieChart(props: {
  /** Empty space around the container. */
  margin?: Partial<Margin> | undefined;
} & Dom): React.ReactElement;

export declare function ScatterChart(props: {
  /** The source data. Each element should be an object. */
  data?: ChartData<unknown> | undefined;
  /** Empty space around the container. */
  margin?: Partial<Margin> | undefined;
} & Omit<Dom, "data">): React.ReactElement;

export declare function Scatter(props: {
  fill?: string | undefined;
  /** The source data. Each element should be an object. */
  data?: ChartData<any> | undefined;
  /** Renders line connecting individual points. */
  line?: boolean | Props | React.ReactElement<SVGElement, string | React.JSXElementConstructor<any>> | ((props: any) => React.ReactElement<SVGElement>) | undefined;
  /** The name of data. */
  name?: string | undefined;
  /** Determines the shape of individual data points. */
  shape?: ScatterCustomizedShape | undefined;
  /** The id of XAxis which is corresponding to the data. Required when there are multiple XAxes. */
  xAxisId?: AxisId | undefined;
  /** The id of YAxis which is corresponding to the data. Required when there are multiple YAxes. */
  yAxisId?: AxisId | undefined;
} & Omit<Dom, "fill" | "data" | "name" | "shape">): React.ReactElement;

export declare function Cell(props: {
  /** The fill color. */
  fill?: string | undefined;
  /** The stroke color. */
  stroke?: string | undefined;
} & Omit<Dom, "fill" | "stroke">): React.ReactElement;

export declare function StatCard(props: {
  /** Label displayed above the value. */
  label: string;
  /** Inline metadata rendered next to the label, e.g. a scope or info tooltip. */
  labelEnd?: React.ReactNode;
  /** Value, trend, and optional caption content. */
  children: React.ReactNode;
  /** Makes the card an interactive button when provided. */
  onClick?: React.MouseEventHandler<HTMLButtonElement> | undefined;
  /** Marks a clickable card as a toggle that is on (`true`) or off (`false`). */
  pressed?: boolean | undefined;
  /** Shown on hover and keyboard focus of a clickable card. */
  tooltip?: React.ReactNode;
  /** Additional classes for the card. */
  className?: string | undefined;
} & Omit<Dom, "label" | "children" | "onClick" | "className">): React.ReactElement;

export declare function StatCardValue(props: {
  /** Value content. */
  children: React.ReactNode;
  /** Additional classes for the value. */
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function StatCardValueRow(props: {
  /** Value and trend content. */
  children: React.ReactNode;
  /** Additional classes for the value row. */
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function StatCardTrend(props: {
  /** Trend content, such as a percentage. */
  children: React.ReactNode;
  /** Direction represented by the arrow icon. */
  direction: "up" | "down";
  /** Semantic color for the trend. */
  sentiment?: "positive" | "negative" | "neutral";
  /** Additional classes for the trend. */
  className?: string | undefined;
} & Omit<Dom, "children" | "direction" | "className">): React.ReactElement;

export declare function StatCardCaption(props: {
  /** Secondary line content. */
  children: React.ReactNode;
  /** Additional classes for the caption. */
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function StatsRow(props: {
  /** Stat cards to lay out in the row. */
  children: React.ReactNode;
  /** Track count at full width, auto-fit by default; cards wrap onto extra rows. */
  columns?: 3 | 4;
  /** Minimum track width; use 192 for labels with inline actions. */
  minCardWidth?: 128 | 192;
  /** Additional classes for the row. */
  className?: string | undefined;
} & Omit<Dom, "children" | "className">): React.ReactElement;

export declare function BarList(props: {
  data: BarListItem[];
  max?: number | undefined;
} & Omit<Dom, "data" | "max">): React.ReactElement;

export declare function Heatmap(props: {
  data: HeatmapRow[];
  baseColor?: string | undefined;
  maxValue?: number | undefined;
} & Omit<Dom, "data">): React.ReactElement;

export declare function SegmentedBar(props: {
  segments: SegmentedBarSegment[];
  total?: number | undefined;
  /** Hairline gaps between segments so same-colored neighbours stay distinguishable. */
  separated?: boolean | undefined;
  /** `list` (default) puts each segment on its own row with the value at the */
  legend?: "none" | "list" | "inline";
  /** Track height: `md` (`h-2.5`, default) or `sm` (`h-1.5`) for compact nodes. */
  size?: "sm" | "md";
} & Omit<Dom, "size">): React.ReactElement;

export declare function BulletChart(props: {
  value: number;
  forecast: number;
  limit: number;
  valueLabel?: string | undefined;
  forecastLabel?: string | undefined;
  limitLabel?: string | undefined;
  valueColor?: string | undefined;
  forecastColor?: string | undefined;
  limitColor?: string | undefined;
  max?: number | undefined;
} & Omit<Dom, "value" | "max">): React.ReactElement;

export declare function IconPlusLarge(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconMinusSmall(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconArrowRotateCounterClockwise(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconArrowUp(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconArrowDown(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCheckmark2Medium(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCrossMedium(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconChevronDownMedium(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconChevronRight(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconBell(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCrossSmall(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function InputGroup(props: {
  variant?: "form" | "header" | "inline" | "default";
} & Dom): React.ReactElement;

export declare function InputGroupAddon(props: {
  align?: "inline-start" | "inline-end" | "block-start" | "block-end";
} & Dom): React.ReactElement;

export declare function InputGroupInput(props: {
  onChange?: ((event: BaseUIEvent<React.ChangeEvent<HTMLInputElement, HTMLInputElement>>) => void) | undefined;
  /** The value of the input. Use when controlled. */
  value?: string | number | readonly string[] | undefined;
  placeholder?: string | undefined;
  type?: React.HTMLInputTypeAttribute | undefined;
} & Omit<Dom, "onChange" | "value" | "placeholder" | "type">): React.ReactElement;

export declare function IconCheckCircle2(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCheckCircle2Fill(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconFolder2(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconLoader(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function Spinner(props: {
  /** Icon size in pixels. */
  size?: number | undefined;
  className?: string | undefined;
  /** Selects the spinner artwork: tracked ring (`"fill"`, default), bare arc */
  variant?: "fill" | "circle" | "loader" | "dots";
  /** Use when adjacent visible text (button label, row copy, tooltip) */
  decorative?: true | undefined;
  /** Sentence-case text equivalent of the pending state. */
  label?: string | undefined;
  /** `true` (default) exposes the label through a `role="status"` live */
  announce?: boolean | undefined;
} & Omit<Dom, "size" | "className" | "label">): React.ReactElement;

export declare function IconChainLink4(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCircleOutline(props: {
} & Dom): React.ReactElement;

export declare function IconCircleCheck(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCircleCheckFill(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCircleDashed(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconCircleHalfFill(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconClock(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconFolder1(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconKanbanView(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconLightBulb(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconListBullets(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconLoadingCircle(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconMagnifyingGlass(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function IconPullRequest(props: {
  ariaHidden?: boolean | undefined;
  maskId?: string | undefined;
} & Dom): React.ReactElement;

export declare function PageLayout(props: {
  /** Also names the browser tab. `title` and `subtitle` are hidden when the page is shown inline in a message and shown when it is opened on its own. For a heading that should show inline too, write it as an element in the content instead. */
  title?: string | undefined;
  /** One sentence under the title saying what the page shows. */
  subtitle?: string | undefined;
  /** Puts a light/dark switch at the top right of the page when it is opened on its own. Left out inline, where the page follows the app's theme. */
  themeToggle?: boolean | undefined;
  /** Drops the 960px cap so the frame spans the window, keeping its padding. No effect in an artifact, whose shell sets the width. */
  fullWidth?: boolean | undefined;
  /** Outside an artifact the frame is a centered column, at most 960px wide with 24px side and 32px top and bottom padding. A class or `style` that sets `max-width` or `padding` replaces those, for a wider or full-bleed page. */
  className?: string | undefined;
  children?: React.ReactNode;
} & Omit<Dom, "title" | "className" | "children">): React.ReactElement;

export declare function Footnote(props: {
  className?: string | undefined;
  children?: React.ReactNode;
} & Omit<Dom, "className" | "children">): React.ReactElement;

export declare function Diagram(props: {
  nodes: { id: string; title: string; sub?: string; group?: string; selected?: boolean; }[];
  edges: { from: string; to: string; label?: string; dim?: boolean; }[];
  groups?: { id: string; label: string; }[] | undefined;
  direction?: "LR" | "TB";
  /** Called with the node's id. Makes nodes focusable and clickable. */
  onNodeClick?: ((id: string) => void) | undefined;
} & Omit<Dom, "direction">): React.ReactElement;

export declare function ZoomArea(props: {
  /** 1 is the content's own size. Above 1 the content pans inside the area by drag or scroll, and hover tooltips inside it (chart tooltips) sit away from the pointer. */
  zoom: number;
  children?: React.ReactNode;
} & Omit<Dom, "children">): React.ReactElement;

export declare function ZoomControls(props: {
  value: number;
  onValueChange: (value: number) => void;
} & Omit<Dom, "value">): React.ReactElement;

export declare function Table(props: {
  /** Rows sit flush in the card, 40px tall at least, with a 1px rule under the */
  rowLines?: boolean | undefined;
  tableClassName?: string | undefined;
  tableStyle?: React.CSSProperties | undefined;
  /** When true, remove the table's card chrome for nesting inside another card. */
  flush?: boolean | undefined;
  /** Classes for the scroll viewport, e.g. a `max-h-*` cap so rows scroll. */
  viewportClassName?: string | undefined;
  /** Which axes the viewport scrolls on; "both" when a height cap makes rows scroll too. */
  scrollOrientation?: "horizontal" | "vertical" | "both";
  /** Keep the header row in view while rows scroll. Needs a viewport height cap and a vertical `scrollOrientation`. */
  stickyHeader?: boolean | undefined;
  /** Keep the first column in view while the table scrolls sideways. */
  stickyFirstColumn?: boolean | undefined;
  /** Neither scroll nor clip, so a `stickyHeader` sticks to the page's scroller */
  followsPageScroll?: boolean | undefined;
  /** Cells pin to this side while the table scrolls sideways. The card's 6px */
  pinnedLeft?: boolean | undefined;
  pinnedRight?: boolean | undefined;
  /** Positioned content over the card, outside the scrolling viewport (e.g. a "+N columns" hint). */
  overlay?: React.ReactNode;
  /** When true, table cells wrap text instead of using whitespace-nowrap. */
  wrapText?: boolean | undefined;
} & Dom): React.ReactElement;

export declare function TableBody(props: {
} & Dom): React.ReactElement;

export declare function TableCell(props: {
  /** Use compact height */
  compact?: boolean | undefined;
  /** Mark the cell as the positioning context for a stretched `TableRowAction`, */
  interactive?: boolean | undefined;
} & Dom): React.ReactElement;

export declare function TableHead(props: {
  /** Use compact height */
  compact?: boolean | undefined;
} & Dom): React.ReactElement;

export declare function SortableTableHead(props: {
  /** This column's current direction; leave unset on the columns that are not sorted. */
  sort?: "asc" | "desc";
  /** Called on click. The page decides the next direction. */
  onSort: () => void;
  /** "end" for a right-aligned (numeric) column: the arrow goes before the label. */
  align?: "start" | "end";
  className?: string | undefined;
  children?: React.ReactNode;
} & Omit<Dom, "className" | "children">): React.ReactElement;

export declare function TableHeader(props: {
} & Dom): React.ReactElement;

export declare function TableRow(props: {
  /** Enable hover highlight effect */
  highlight?: boolean | undefined;
  /** Mark the row as the positioning context for a stretched `TableRowAction`, */
  interactive?: boolean | undefined;
} & Dom): React.ReactElement;

export type VisitErrorSurface = string | false;

export type SimpleComboboxOption = { value: string; label: string; disabled?: boolean; tooltip?: string; icon?: React.ReactNode; };

export type SimpleSelectOption = { value: string; label: string; };

export type ChartConfig = { [x: string]: { label?: React.ReactNode; icon?: React.ComponentType<{ className?: string; }>; color?: string; }; };

export type ContentType<TValue extends ValueType = ValueType, TName extends NameType = NameType> = ReactElement | ((props: TooltipContentProps<TValue, TName>) => ReactNode);

export type TooltipPayload = readonly TooltipPayloadEntry[];

export type TooltipPayloadEntry = Payload<ValueType, NameType>;

export type GridLineType = boolean | React.SVGProps<SVGLineElement> | React.ReactElement<SVGElement, string | React.JSXElementConstructor<any>> | ((props: GridLineTypeFunctionProps) => React.ReactElement<SVGElement>);

export type ImplicitLabelType = string | number | boolean | React.ReactElement<SVGElement, string | React.JSXElementConstructor<any>> | ((props: any) => RenderableText | React.ReactElement) | (Omit<React.SVGProps<SVGTextElement>, "viewBox"> & LabelProps & { dataKey?: DataKey<any>; });

export type AxisDomain = readonly string[] | readonly number[] | readonly [AxisDomainItem, AxisDomainItem] | (([dataMin, dataMax]: NumberDomain, allowDataOverflow: boolean) => NumberDomain);

export type AxisTick = string | number;

export type AxisInterval = number | "preserveStart" | "preserveEnd" | "preserveStartEnd" | "equidistantPreserveStart" | "equidistantPreserveEnd";

export type ImplicitLabelListType = boolean | LabelContentType | Props;

export type RectRadius = number | [number, number, number, number];

export type AxisId = string | number;

export type StackId = string | number;

export type CurveType = "step" | "linear" | "basis" | "basisClosed" | "basisOpen" | "bumpX" | "bumpY" | "bump" | "linearClosed" | "natural" | "monotoneX" | "monotoneY" | "monotone" | "stepBefore" | "stepAfter" | CurveFactory;

export type DotType = boolean | ((props: DotItemDotProps) => React.ReactNode) | Partial<Props> | React.ReactElement<React.SVGProps<SVGElement>, string | React.JSXElementConstructor<any>>;

export type ChartData<DataPointType = unknown> = ReadonlyArray<DataPointType>;

export type PieLabel = boolean | LabelListPropsWithPosition | Partial<PieLabelRenderProps> | ((props: PieLabelRenderProps) => React.ReactNode | React.ReactElement<SVGElement>) | React.ReactElement<SVGElement, string | React.JSXElementConstructor<any>>;

export type PieLabelLine = boolean | React.SVGProps<SVGPathElement> | React.ReactElement<SVGElement, string | React.JSXElementConstructor<any>> | ((props: any) => React.ReactElement<SVGElement>);

export type ScatterCustomizedShape = ActiveShape<ScatterShapeProps, SVGPathElement & InnerSymbolsProp> | SymbolType;

export type BarListItem = { label: string; value: number; color?: string; valueLabel?: string; href?: React.AnchorHTMLAttributes<HTMLAnchorElement>["href"]; onClick?: React.MouseEventHandler<HTMLElement>; onAuxClick?: React.MouseEventHandler<HTMLAnchorElement>; };

export type HeatmapRow = { label: string; cells: Array<{ label: string; value: number; }>; };

export type SegmentedBarSegment = { label: string; labelContent?: React.ReactNode; value: number; color?: string; valueLabel?: React.ReactNode; href?: React.AnchorHTMLAttributes<HTMLAnchorElement>["href"]; onClick?: React.ButtonHTMLAttributes<HTMLButtonElement>["onClick"]; render?: React.ReactElement; };

// Opaque stand-ins for bundled third-party prop types.
type ActiveShape<P = Record<string, any>, E = SVGElement> = React.ReactElement | ((props: P) => React.ReactElement | null | undefined) | React.SVGProps<E> | boolean;
type AwaitedReactNode = any;
type AxisDomainItem = any;
type BaseUIEvent<E = any> = E;
type CheckboxRootState = any;
type CollisionAvoidance = any;
type ComponentRenderFn<P = any, S = any> = (props: P, state: S) => React.ReactElement;
type CurveFactory = any;
type DataKey<T = any> = string | number | ((obj: T) => any);
type DialogCloseState = any;
type DialogDescriptionState = any;
type DialogPopupState = any;
type DialogTitleState = any;
type DialogTriggerState = any;
type DotItemDotProps = any;
type Formatter<V = any, N = any> = (...args: any[]) => any;
type GridLineTypeFunctionProps = any;
type HTMLProps = any;
type InnerSymbolsProp = any;
type LabelContentType = any;
type LabelListPropsWithPosition<T = any> = Record<string, any>;
type LabelProps = any;
type LegendPayload = any;
type Margin = any;
type MenuCheckboxItemIndicatorProps = any;
type MenuCheckboxItemProps = any;
type MenuRadioGroupProps = any;
type MenuRadioItemIndicatorProps = any;
type MenuRadioItemProps = any;
type MenuRadioItemState = any;
type MenuTriggerState = any;
type NameType = any;
type NumberDomain = any;
type Payload<V = any, N = any> = Record<string, any>;
type PieLabelRenderProps = any;
type Props = any;
type ReactElement = React.ReactElement;
type ReactI18NextChildren = any;
type ReactNode = React.ReactNode;
type RenderableText = any;
type ScatterShapeProps = any;
type ScrollAreaContentState = any;
type SymbolType = any;
type TooltipContentProps<V = any, N = any> = Record<string, any>;
type ValueType = any;
declare namespace TabsTab { type Value = any; }
