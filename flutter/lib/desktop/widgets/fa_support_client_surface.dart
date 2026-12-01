import 'package:flutter/material.dart';
import 'fa_support_desk_art.dart';
import 'fa_support_update_policy.dart';

/// Client-facing preview. All live state and actions are supplied by the host.
class FaSupportClientSurface extends StatelessWidget {
  const FaSupportClientSurface({
    super.key,
    required this.status,
    required this.access,
    required this.showInstall,
    required this.onTechnical,
    required this.warning,
    this.onRequest,
    this.onSchedule,
    this.onInstall,
    this.onUpdate,
    this.updateState = FaSupportUpdateState.unavailable,
    this.onLicense,
  });

  final Widget status, access, warning;
  final bool showInstall;
  final FaSupportUpdateState updateState;
  final VoidCallback onTechnical;
  final VoidCallback? onRequest, onSchedule, onInstall, onUpdate, onLicense;

  static const logo = 'assets/fa_support_institutional.png';
  static const blue = Color(0xFF075EE1);

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final fg = dark ? const Color(0xFFE9EEF5) : const Color(0xFF0B1C35);
    final bg = dark ? const Color(0xFF07172E) : const Color(0xFFF7FAFD);
    final green = dark ? const Color(0xFF80D99A) : const Color(0xFF087629);
    final footer = dark ? const Color(0xFF102644) : const Color(0xFFEAF2FB);
    final scale = MediaQuery.textScalerOf(context).scale(16) / 16;
    return ColoredBox(
      color: bg,
      child: LayoutBuilder(builder: (context, constraints) {
        final wide = constraints.maxWidth >= 700 && scale <= 1.25;
        final horizontal = wide ? 28.0 : 18.0;
        final controls = Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          mainAxisSize: MainAxisSize.min,
          children: [
            status,
            const SizedBox(height: 18),
            access,
          ],
        );
        final request = Tooltip(
          message: onRequest == null
              ? 'Canal de atendimento ainda não configurado'
              : 'Solicitar atendimento',
          child: DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                  colors: onRequest == null
                      ? [const Color(0xFF557FAE), const Color(0xFF557FAE)]
                      : [const Color(0xFF0785F7), const Color(0xFF0745BC)],
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter),
              borderRadius: BorderRadius.circular(11),
              boxShadow: onRequest == null
                  ? []
                  : [
                      BoxShadow(
                          color: const Color(0xFF075EE1).withOpacity(.18),
                          blurRadius: 8,
                          offset: const Offset(0, 4)),
                    ],
            ),
            child: FilledButton.icon(
              style: FilledButton.styleFrom(
                minimumSize: const Size(0, 58),
                backgroundColor: Colors.transparent,
                disabledBackgroundColor: Colors.transparent,
                foregroundColor: Colors.white,
                disabledForegroundColor: Colors.white,
                shadowColor: Colors.transparent,
                shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(11)),
              ),
              onPressed: onRequest,
              icon: const Icon(Icons.headset_mic_outlined, size: 24),
              label: const Text('Solicitar atendimento',
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            ),
          ),
        );
        final schedule = Tooltip(
          message: onSchedule == null
              ? 'WhatsApp institucional ainda não configurado'
              : 'Agendar pelo WhatsApp',
          child: OutlinedButton.icon(
            style: OutlinedButton.styleFrom(
              minimumSize: const Size(0, 58),
              backgroundColor:
                  dark ? const Color(0xFF102644) : const Color(0xFFF6FBF7),
              disabledBackgroundColor:
                  dark ? const Color(0xFF102644) : const Color(0xFFF6FBF7),
              foregroundColor: fg,
              disabledForegroundColor: fg.withOpacity(.55),
              side: BorderSide(color: green),
              shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(11)),
            ),
            onPressed: onSchedule,
            icon: Icon(Icons.chat_bubble_outline,
                size: 23,
                color: onSchedule == null ? green.withOpacity(.55) : green),
            label: const Text('Agendar pelo WhatsApp',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 17, fontWeight: FontWeight.w700)),
          ),
        );
        final actions = wide
            ? Row(children: [
                Expanded(child: request),
                const SizedBox(width: 14),
                Expanded(child: schedule)
              ])
            : Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [request, const SizedBox(height: 10), schedule]);
        return SingleChildScrollView(
          child: ConstrainedBox(
            constraints: BoxConstraints(minHeight: constraints.maxHeight),
            child: CustomPaint(
              key: const ValueKey('fa-support-continuous-background'),
              painter: _ContinuousBackground(dark: dark),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  _SupportBanner(
                      showInstall: showInstall,
                      onInstall: onInstall,
                      onUpdate: onUpdate,
                      updateState: updateState),
                  Padding(
                    padding:
                        EdgeInsets.fromLTRB(horizontal, 14, horizontal, 15),
                    child: Center(
                      child: ConstrainedBox(
                        constraints: const BoxConstraints(maxWidth: 1000),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            if (wide)
                              Row(
                                crossAxisAlignment: CrossAxisAlignment.center,
                                children: [
                                  Expanded(flex: 65, child: controls),
                                  const SizedBox(width: 20),
                                  const Expanded(
                                      flex: 35,
                                      child: FaSupportDeskArt(
                                          key:
                                              ValueKey('fa-support-desk-art'))),
                                ],
                              )
                            else
                              Center(
                                  child: ConstrainedBox(
                                constraints:
                                    const BoxConstraints(maxWidth: 560),
                                child: controls,
                              )),
                            const SizedBox(height: 24),
                            actions,
                            const SizedBox(height: 20),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                  horizontal: 14, vertical: 10),
                              decoration: BoxDecoration(
                                color: dark
                                    ? const Color(0xFF14324F)
                                    : const Color(0xFFE2EFFB),
                                borderRadius: BorderRadius.circular(12),
                              ),
                              child: Center(
                                child: Row(
                                  key: const ValueKey(
                                      'fa-support-security-notice'),
                                  mainAxisSize: MainAxisSize.min,
                                  mainAxisAlignment: MainAxisAlignment.center,
                                  crossAxisAlignment: CrossAxisAlignment.center,
                                  children: [
                                    const Icon(Icons.verified_user_outlined,
                                        size: 26, color: Color(0xFF156CDA)),
                                    const SizedBox(width: 12),
                                    Container(
                                        width: 1,
                                        height: 24,
                                        color: const Color(0xFF93B9E5)),
                                    const SizedBox(width: 12),
                                    Flexible(
                                        child: Text(
                                      'Confira a solicitação antes de autorizar o acesso remoto.',
                                      textAlign: TextAlign.center,
                                      style: TextStyle(color: fg, fontSize: 14),
                                    )),
                                  ],
                                ),
                              ),
                            ),
                            warning,
                          ],
                        ),
                      ),
                    ),
                  ),
                  Container(
                    decoration: BoxDecoration(
                      color: footer,
                      border: Border(
                          top: BorderSide(
                              color: dark
                                  ? const Color(0xFF28445F)
                                  : const Color(0xFFD0E1F5))),
                    ),
                    padding:
                        const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
                    child: Wrap(
                      alignment: WrapAlignment.center,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      spacing: 10,
                      children: [
                        Text('Prévia G5',
                            style: TextStyle(color: fg, fontSize: 12)),
                        _FooterLink(
                            label: 'Licença e código-fonte',
                            icon: Icons.code,
                            onPressed: onLicense),
                        _FooterLink(
                            label: 'Configurações',
                            icon: Icons.settings_outlined,
                            onPressed: onTechnical),
                        Text('Baseado em RustDesk 1.5.3',
                            style: TextStyle(
                                color: fg,
                                fontSize: 12,
                                fontStyle: FontStyle.italic)),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      }),
    );
  }
}

class _FooterLink extends StatelessWidget {
  const _FooterLink(
      {required this.label,
      required this.icon,
      required this.onPressed,
      this.unavailable,
      this.header = false,
      this.highlight = false,
      this.activeTooltip});
  final String label;
  final IconData icon;
  final VoidCallback? onPressed;
  final String? unavailable;
  final bool header, highlight;
  final String? activeTooltip;

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final active = dark ? const Color(0xFF75BCFF) : const Color(0xFF075EE1);
    final inactive = dark ? const Color(0xFF8CAACB) : const Color(0xFF5579A6);
    return Tooltip(
      message: onPressed == null
            ? (unavailable ?? 'Indisponível')
            : (activeTooltip ?? label),
      child: TextButton.icon(
        style: TextButton.styleFrom(
          foregroundColor: highlight ? Colors.white : active,
          disabledForegroundColor: inactive,
          backgroundColor: highlight
                ? const Color(0xFF075EE1)
                : header
                  ? (dark ? const Color(0xFF163654) : const Color(0xFFF7FBFF))
              : Colors.transparent,
          disabledBackgroundColor: header
              ? (dark ? const Color(0xFF163654) : const Color(0xFFEAF2FB))
              : Colors.transparent,
          elevation: 0,
          shadowColor: Colors.transparent,
          side: header
              ? BorderSide(color: const Color(0xFF8ABAF7))
              : BorderSide.none,
          shape:
              RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          padding:
              EdgeInsets.symmetric(horizontal: header ? 12 : 8, vertical: 4),
          minimumSize: Size(0, header ? 42 : 36),
          textStyle: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
        ),
        onPressed: onPressed,
        icon: Icon(icon, size: 17),
        label: Text(label),
      ),
    );
  }
}

class _SupportBanner extends StatelessWidget {
  const _SupportBanner(
      {required this.showInstall, required this.updateState, this.onInstall, this.onUpdate});
  final bool showInstall;
  final VoidCallback? onInstall, onUpdate;
  final FaSupportUpdateState updateState;

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final fg = dark ? const Color(0xFFF1F7FF) : const Color(0xFF0B1C35);
    final muted = dark ? const Color(0xFFC4DBF5) : const Color(0xFF38577B);
    return DecoratedBox(
      decoration: BoxDecoration(
        gradient: dark
            ? LinearGradient(
                colors: dark
                    ? [
                        const Color(0xFF0A1E38),
                        const Color(0xFF12385D),
                        const Color(0xFF164A80)
                      ]
                    : [
                        const Color(0xFFF9FBFF),
                        const Color(0xFFE8F4FF),
                        const Color(0xFF9ACBF5)
                      ])
            : null,
      ),
      child: CustomPaint(
        painter: dark ? _CircuitWaves(dark: dark) : null,
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 16),
          child: LayoutBuilder(builder: (context, constraints) {
            final scale = MediaQuery.textScalerOf(context).scale(16) / 16;
            final wide = constraints.maxWidth >= 700 && scale <= 1.25;
            final mark = ClipOval(
                child: Image.asset(FaSupportClientSurface.logo,
                    width: wide ? 104 : 66,
                    height: wide ? 104 : 66,
                    fit: BoxFit.contain,
                    semanticLabel: 'F A Tecnologia'));
            final words = Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text('F A Support',
                    style: TextStyle(
                        color: fg,
                        fontSize: wide ? 32 : 24,
                        height: 1.12,
                        fontWeight: FontWeight.w800)),
                const SizedBox(height: 5),
                Text('Suporte remoto da F A Tecnologia',
                    style: TextStyle(color: muted, fontSize: 15)),
              ],
            );
            final policy = FaSupportUpdatePolicy(updateState);
            final canUpdate = policy.available && onUpdate != null;
            final update = _FooterLink(
                header: true,
                label: 'Atualizar',
                icon: Icons.refresh,
                unavailable: policy.available ? 'Atualizador institucional indisponível' : policy.tooltip,
                activeTooltip: policy.tooltip,
                highlight: canUpdate,
                onPressed: canUpdate ? onUpdate : null);
            final install = _FooterLink(
                header: true,
                label: 'Instalar',
                icon: Icons.download_outlined,
                unavailable: 'Instalador próprio pendente de homologação',
                onPressed: onInstall);
            final identity = Row(children: [
              mark,
              const SizedBox(width: 14),
              Container(
                  width: 1,
                  height: wide ? 66 : 48,
                  color: const Color(0xFF98B9DC)),
              const SizedBox(width: 14),
              Expanded(child: words),
            ]);
            return wide
                ? Row(children: [
                    Expanded(child: identity),
                    const SizedBox(width: 8),
                    Row(mainAxisSize: MainAxisSize.min, children: [
                      update,
                      if (showInstall) const SizedBox(width: 10),
                      if (showInstall) install
                    ]),
                  ])
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    mainAxisSize: MainAxisSize.min,
                    children: [
                        identity,
                        const SizedBox(height: 8),
                        Wrap(
                            alignment: WrapAlignment.end,
                            children: [update, if (showInstall) install])
                      ]);
          }),
        ),
      ),
    );
  }
}

class _CircuitWaves extends CustomPainter {
  const _CircuitWaves({required this.dark});
  final bool dark;
  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    final wave = Path()
      ..moveTo(0, h)
      ..cubicTo(w * .25, h * .84, w * .49, h * 1.10, w * .69, h * .52)
      ..cubicTo(w * .80, h * .20, w * .84, 0, w, 0)
      ..lineTo(w, h)
      ..close();
    canvas.drawPath(
        wave,
        Paint()
          ..shader = LinearGradient(
                  colors: dark
                      ? [const Color(0xFF173A5A), const Color(0xFF0754A0)]
                      : [
                          const Color(0xFFDAEEFF),
                          const Color(0xFF70B9F5),
                          const Color(0xFF1475D7)
                        ])
              .createShader(Rect.fromLTWH(0, 0, w, h)));
    final pen = Paint()
      ..color = const Color(0xFF64C6FF).withOpacity(.65)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.2;
    for (var i = 0; i < 4; i++) {
      final x = w * (.66 + i * .035), y = h * (.58 + i * .085);
      final p = Path()
        ..moveTo(x, y)
        ..lineTo(x + w * .05, y)
        ..lineTo(x + w * .11, y - h * .22)
        ..lineTo(w, y - h * .22);
      canvas.drawPath(p, pen);
      canvas.drawCircle(
          Offset(x, y), 2, Paint()..color = const Color(0xFFB7E5FF));
    }
  }

  @override
  bool shouldRepaint(covariant _CircuitWaves oldDelegate) =>
      oldDelegate.dark != dark;
}

/* One continuous, non-interactive canvas behind the header and main content.
 * The image fades into this canvas instead of sitting on a separate tile. */
class _ContinuousBackground extends CustomPainter {
  const _ContinuousBackground({required this.dark});
  final bool dark;
  @override
  void paint(Canvas canvas, Size size) {
    if (dark || size.isEmpty) return;
    final w = size.width, h = size.height;
    final bounds = Offset.zero & size;
    canvas.drawRect(
        bounds,
        Paint()
          ..shader = const LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [Color(0xFFF8FAFF), Color(0xFFF0F6FD), Color(0xFFDDEDFB)],
            stops: [0, .47, 1],
          ).createShader(bounds));
    // Light blue glow extends from the header through the illustration area.
    canvas.drawRect(
        bounds,
        Paint()
          ..shader = const RadialGradient(
            center: Alignment(.96, -.58),
            radius: .83,
            colors: [Color(0xFFB6DEFC), Color(0x00B6DEFC)],
          ).createShader(bounds));
    final upper = Path()
      ..moveTo(w * .66, 0)
      ..lineTo(w * .81, 0)
      ..cubicTo(w * .68, h * .07, w * .64, h * .29, w * .35, h * .36)
      ..cubicTo(w * .56, h * .21, w * .56, h * .08, w * .66, 0)
      ..close();
    canvas.drawPath(
        upper,
        Paint()
          ..shader = const LinearGradient(
            begin: Alignment.topRight,
            end: Alignment.bottomLeft,
            colors: [Color(0x7063B7F8), Color(0x0088C8F9)],
          ).createShader(bounds));
    final sweeping = Path()
      ..moveTo(w, h * .22)
      ..cubicTo(w * .87, h * .23, w * .80, h * .33, w * .72, h * .45)
      ..cubicTo(w * .65, h * .56, w * .60, h * .64, w * .48, h * .72)
      ..cubicTo(w * .75, h * .69, w * .87, h * .57, w, h * .52)
      ..close();
    canvas.drawPath(
        sweeping,
        Paint()
          ..shader = const LinearGradient(
            begin: Alignment.centerRight,
            end: Alignment.centerLeft,
            colors: [Color(0x6BA0D5FB), Color(0x0095D1FA)],
          ).createShader(bounds));
    final lower = Path()
      ..moveTo(w, h * .46)
      ..cubicTo(w * .89, h * .48, w * .85, h * .63, w * .64, h * .70)
      ..cubicTo(w * .83, h * .70, w * .93, h * .63, w, h * .59)
      ..close();
    canvas.drawPath(
        lower,
        Paint()
          ..shader = const LinearGradient(
            begin: Alignment.centerRight,
            end: Alignment.centerLeft,
            colors: [Color(0x6B53AFF5), Color(0x0053AFF5)],
          ).createShader(bounds));
  }

  @override
  bool shouldRepaint(covariant _ContinuousBackground oldDelegate) =>
      oldDelegate.dark != dark;
}
