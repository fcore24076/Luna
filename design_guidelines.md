# Design Guidelines: Spotify Now Playing App

## Design Approach
**Reference-Based Approach** - Drawing inspiration from Spotify's design language: bold typography, card-based layouts, dark-mode aesthetic structure, and focus on album artwork as the primary visual element.

## Core Design Principles
- **Content-First**: Album artwork is the hero element
- **Real-time Focus**: Clear visual feedback for playback state
- **Minimal Distraction**: Clean interface that doesn't compete with music experience

## Layout System

**Spacing Primitives**: Use Tailwind units of 4, 6, 8, and 12 for consistent spacing (p-4, gap-6, mb-8, p-12)

**Container Structure**:
```
- Full viewport height (h-screen)
- Centered content (flex items-center justify-center)
- Max-width constraint: max-w-md for focused experience
- Padding: p-6 on mobile, p-8 on desktop
```

## Typography Hierarchy

**Font Families**: 
- Primary: Inter or system-ui for clean readability
- All weights from 400 (regular) to 700 (bold)

**Type Scale**:
- Track Title: text-2xl md:text-3xl font-bold
- Artist Names: text-base md:text-lg font-medium
- Album Name: text-sm font-normal
- Status Text: text-sm font-medium
- Metadata (time, etc.): text-xs font-normal

## Component Library

### Primary Card Component
- Album artwork container: Square aspect ratio, rounded-lg (rounded-lg shadow-2xl)
- Size: w-64 h-64 on mobile, w-80 h-80 on desktop
- Smooth image loading with fade-in effect

### Track Information Stack
- Vertical stack with gap-2
- Text truncation for long titles (truncate)
- Artist names separated by commas or bullets
- Album name in muted styling

### Playback Status Indicator
- Position: Top-right or centered above artwork
- Animated pulse dot for "playing" state
- Static icon for "paused" 
- Empty state message when nothing playing

### Loading State
- Skeleton loaders matching final layout
- Pulsing animation on placeholder elements
- Same dimensions as actual content

### Empty State
- Large Spotify icon or music note icon
- "Nothing playing" message
- Centered layout maintaining card structure

## Interaction Patterns

**Auto-refresh**:
- Subtle fade transition when track changes (transition-opacity duration-300)
- No disruptive animations
- Progress indicator optional

**Responsive Behavior**:
- Mobile: Single column, artwork ~256px
- Desktop: Same layout, artwork ~320px
- Maintains vertical centering at all sizes

## Accessibility
- Alt text for album artwork
- ARIA labels for playback status
- Semantic HTML for track information hierarchy
- Focus states on any interactive elements (if added later)

## Asset Requirements

**Icons**: Use Heroicons via CDN
- Musical note icon for empty state
- Play/pause icons for status indicator
- Use 24px (h-6 w-6) size consistently

**Images**: 
- Album artwork from Spotify API
- Fallback placeholder for missing artwork
- Loading state uses gradient placeholder

## Technical Specifications

**Card Shadow**: Use shadow-2xl for depth
**Border Radius**: rounded-lg for artwork and cards (8px)
**Transitions**: transition-all duration-300 for smooth state changes
**Grid/Flex**: Flexbox for all layouts (no CSS Grid needed)

This minimalist approach focuses on what matters: the music. The album artwork dominates, typography is clear and hierarchical, and the interface stays out of the way while providing all necessary information at a glance.