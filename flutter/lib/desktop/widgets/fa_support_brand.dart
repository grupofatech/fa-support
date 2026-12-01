import 'package:flutter/material.dart';

/// Experimental G3 artwork, not the definitive institutional logo.
class FaSupportBrandHeader extends StatelessWidget {
  const FaSupportBrandHeader({super.key, this.institutionalLogo});
  final Widget? institutionalLogo;
  static const productName = 'F A Support';
  static const navy = Color(0xFF0B1C35);
  static const blue = Color(0xFF156CDA);
  static const sky = Color(0xFF29A0FF);

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    return DecoratedBox(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [navy, dark ? const Color(0xFF12355E) : blue],
        ),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: LayoutBuilder(builder: (context, constraints) {
          final mark = institutionalLogo ??
              const ExcludeSemantics(child: FaSupportBrandArtwork());
          final words = Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(productName,
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                      color: Colors.white, fontWeight: FontWeight.w700)),
              const SizedBox(height: 4),
              Text('Suporte remoto da F A Tecnologia',
                  style: Theme.of(context)
                      .textTheme
                      .bodyMedium
                      ?.copyWith(color: const Color(0xFFE9EEF5))),
            ],
          );
          final narrow = constraints.maxWidth < 330 ||
              MediaQuery.textScalerOf(context).scale(16) > 20;
          return narrow
              ? Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: [mark, const SizedBox(height: 12), words])
              : Row(children: [
                  mark,
                  const SizedBox(width: 16),
                  Expanded(child: words),
                ]);
        }),
      ),
    );
  }
}

class FaSupportBrandArtwork extends StatelessWidget {
  const FaSupportBrandArtwork({super.key});

  @override
  Widget build(BuildContext context) => SizedBox(
        width: 112,
        height: 88,
        child: Stack(children: [
          Positioned(
            left: 12,
            top: 15,
            child: Container(
              width: 86,
              height: 56,
              decoration: BoxDecoration(
                color: FaSupportBrandHeader.navy,
                border: Border.all(color: FaSupportBrandHeader.sky, width: 2),
                borderRadius: BorderRadius.circular(9),
              ),
              child: const Center(
                  child: Icon(Icons.headset_mic_outlined,
                      size: 34, color: Colors.white)),
            ),
          ),
          Positioned(
              left: 49,
              top: 71,
              child: Container(width: 12, height: 6, color: Colors.white70)),
          Positioned(
              left: 36,
              top: 77,
              child: Container(width: 38, height: 3, color: Colors.white70)),
          const Positioned(
              left: 0,
              top: 0,
              child: _ArtworkCard(icon: Icons.chat_bubble_outline)),
          const Positioned(
              right: 0,
              bottom: 0,
              child: _ArtworkCard(icon: Icons.shield_outlined)),
        ]),
      );
}

class _ArtworkCard extends StatelessWidget {
  const _ArtworkCard({required this.icon});
  final IconData icon;
  @override
  Widget build(BuildContext context) => Container(
        width: 28,
        height: 28,
        decoration: BoxDecoration(
          color: const Color(0xFFE9EEF5),
          borderRadius: BorderRadius.circular(7),
          border: Border.all(color: FaSupportBrandHeader.sky),
        ),
        child: Icon(icon, size: 17, color: FaSupportBrandHeader.navy),
      );
}
