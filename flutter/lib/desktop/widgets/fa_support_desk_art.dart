import 'package:flutter/material.dart';

/// Decorative artwork for the clean client layout, drawn locally in Flutter.
/// No status, data, or controls are represented by the illustration.
class FaSupportDeskArt extends StatelessWidget {
  const FaSupportDeskArt({super.key});

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
        child: Theme.of(context).brightness == Brightness.dark
            ? const AspectRatio(
                aspectRatio: 1.08, child: CustomPaint(painter: _DeskPainter()))
            : ShaderMask(
                blendMode: BlendMode.dstIn,
                shaderCallback: (rect) => const LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    Colors.transparent,
                    Colors.white,
                    Colors.white,
                    Colors.transparent
                  ],
                  stops: [0, .085, .85, 1],
                ).createShader(rect),
                child: ShaderMask(
                  blendMode: BlendMode.dstIn,
                  shaderCallback: (rect) => const LinearGradient(
                    colors: [
                      Colors.transparent,
                      Colors.white,
                      Colors.white,
                      Colors.transparent
                    ],
                    stops: [0, .045, .88, 1],
                  ).createShader(rect),
                  child: Image.asset(
                    'assets/fa_support_desk_art.png',
                    fit: BoxFit.contain,
                    errorBuilder: (context, error, stackTrace) =>
                        const AspectRatio(
                            aspectRatio: 1.08,
                            child: CustomPaint(painter: _DeskPainter())),
                  ),
                ),
              ),
      );
}

class _DeskPainter extends CustomPainter {
  const _DeskPainter();

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    canvas.scale(size.width / 320, size.height / 296);
    Paint fill(Color color) => Paint()..color = color;
    final shadow = Paint()
      ..color = const Color(0xFF498FD3).withOpacity(.23)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 12);
    canvas.drawOval(const Rect.fromLTWH(10, 221, 300, 40), shadow);
    final halo = Paint()
      ..shader =
          const RadialGradient(colors: [Color(0x4865B7FF), Color(0x0065B7FF)])
              .createShader(const Rect.fromLTWH(3, 0, 315, 290));
    canvas.drawRect(const Rect.fromLTWH(3, 0, 315, 290), halo);

    // Plant: tapered pot, curved stems and softly shaded leaves.
    final stem = Paint()
      ..color = const Color(0xFF31853B)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.4
      ..strokeCap = StrokeCap.round;
    for (final tip in const [
      Offset(30, 58),
      Offset(65, 20),
      Offset(100, 48),
      Offset(27, 103)
    ]) {
      final branch = Path()
        ..moveTo(65, 172)
        ..quadraticBezierTo(69, 105, tip.dx, tip.dy);
      canvas.drawPath(branch, stem);
    }
    void leaf(Offset from, Offset to, double bend) {
      final dx = to.dx - from.dx, dy = to.dy - from.dy;
      final p = Path()
        ..moveTo(from.dx, from.dy)
        ..quadraticBezierTo(from.dx + dx * .38 - dy * bend,
            from.dy + dy * .38 + dx * bend, to.dx, to.dy)
        ..quadraticBezierTo(from.dx + dx * .78 + dy * bend,
            from.dy + dy * .78 - dx * bend, from.dx, from.dy)
        ..close();
      canvas.drawPath(
          p,
          Paint()
            ..shader = const LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [Color(0xFF99DB64), Color(0xFF229342)])
                .createShader(p.getBounds()));
      canvas.drawLine(
          from,
          to,
          Paint()
            ..color = const Color(0x7061A84D)
            ..strokeWidth = 1);
    }

    leaf(const Offset(65, 100), const Offset(17, 56), .36);
    leaf(const Offset(66, 84), const Offset(58, 12), .35);
    leaf(const Offset(69, 103), const Offset(121, 49), .36);
    leaf(const Offset(61, 126), const Offset(13, 102), .34);
    leaf(const Offset(70, 128), const Offset(114, 91), .28);
    final pot = Path()
      ..moveTo(35, 153)
      ..lineTo(94, 153)
      ..lineTo(85, 203)
      ..quadraticBezierTo(64, 215, 44, 203)
      ..close();
    canvas.drawPath(
        pot,
        Paint()
          ..shader = const LinearGradient(colors: [
            Color(0xFFEFF8FF),
            Color(0xFFB6D0E8),
            Color(0xFFF8FBFF)
          ]).createShader(pot.getBounds()));
    canvas.drawOval(
        const Rect.fromLTWH(35, 149, 59, 11), fill(const Color(0xFFD9E9F6)));

    // Laptop silhouette, screen and keyboard.
    final screen = Path()
      ..moveTo(119, 77)
      ..lineTo(291, 55)
      ..quadraticBezierTo(304, 54, 301, 68)
      ..lineTo(282, 202)
      ..lineTo(98, 216)
      ..close();
    canvas.drawPath(screen, fill(const Color(0xFF082447)));
    final panel = Path()
      ..moveTo(125, 84)
      ..lineTo(294, 64)
      ..lineTo(275, 195)
      ..lineTo(106, 207)
      ..close();
    canvas.drawPath(
        panel,
        Paint()
          ..shader = const LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [
                Color(0xFF40B6FF),
                Color(0xFF0675EB),
                Color(0xFF0444B4)
              ]).createShader(panel.getBounds()));
    final headset = Paint()
      ..color = Colors.white
      ..style = PaintingStyle.stroke
      ..strokeWidth = 7
      ..strokeCap = StrokeCap.round;
    canvas.drawArc(const Rect.fromLTWH(166, 108, 65, 65), 3.14159, 3.14159,
        false, headset);
    canvas.drawRRect(
        RRect.fromRectAndRadius(
            const Rect.fromLTWH(162, 138, 13, 28), const Radius.circular(6)),
        fill(Colors.white));
    canvas.drawRRect(
        RRect.fromRectAndRadius(
            const Rect.fromLTWH(224, 138, 13, 28), const Radius.circular(6)),
        fill(Colors.white));
    canvas.drawPath(
        Path()
          ..moveTo(230, 164)
          ..quadraticBezierTo(226, 182, 204, 182),
        headset);
    canvas.drawRRect(
        RRect.fromRectAndRadius(
            const Rect.fromLTWH(190, 176, 19, 10), const Radius.circular(5)),
        fill(Colors.white));
    final deck = Path()
      ..moveTo(98, 216)
      ..lineTo(282, 202)
      ..lineTo(305, 220)
      ..lineTo(88, 244)
      ..lineTo(15, 224)
      ..close();
    canvas.drawPath(
        deck,
        Paint()
          ..shader = const LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [
                Color(0xFFEAF5FF),
                Color(0xFF9ABAD9),
                Color(0xFFEDF7FF)
              ]).createShader(deck.getBounds()));
    final front = Path()
      ..moveTo(15, 224)
      ..lineTo(88, 244)
      ..lineTo(305, 220)
      ..lineTo(303, 226)
      ..lineTo(89, 250)
      ..lineTo(16, 231)
      ..close();
    canvas.drawPath(front, fill(const Color(0xFF6299C7)));
    final keys = Paint()
      ..color = const Color(0xFF153D68)
      ..strokeWidth = 2.2;
    for (var i = 0; i < 4; i++) {
      for (var j = 0; j < 12; j++) {
        final x = 99 + j * 12.0 - i * 6;
        final y = 218 + i * 3.1 - j * .9;
        canvas.drawLine(Offset(x, y), Offset(x + 7, y - .6), keys);
      }
    }
    canvas.drawPath(
        Path()
          ..moveTo(111, 231)
          ..lineTo(165, 225)
          ..lineTo(184, 230)
          ..lineTo(128, 237)
          ..close(),
        Paint()
          ..color = const Color(0xFF6B98BF)
          ..style = PaintingStyle.stroke
          ..strokeWidth = .9);
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _DeskPainter oldDelegate) => false;
}
