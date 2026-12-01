import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

/// Uses the engine's live ID controller, never a generated example ID.
/// The caller owns the controller and decides whether an ID is available.
class FaSupportAccessCard extends StatefulWidget {
  const FaSupportAccessCard({super.key, required this.id});
  final ValueListenable<TextEditingValue> id;
  @override
  State<FaSupportAccessCard> createState() => _FaSupportAccessCardState();
}

class _FaSupportAccessCardState extends State<FaSupportAccessCard> {
  String? _feedback;
  String? _feedbackId;
  bool _copying = false;

  Future<void> _copy(String value) async {
    if (_copying) return;
    setState(() {
      _copying = true;
      _feedback = null;
    });
    String message;
    try {
      await Clipboard.setData(ClipboardData(text: value));
      message = 'ID copiado';
    } catch (_) {
      message = 'Não foi possível copiar o ID';
    }
    if (mounted) {
      setState(() {
        _copying = false;
        _feedback = message;
        _feedbackId = value;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    return ValueListenableBuilder<TextEditingValue>(
      valueListenable: widget.id,
      builder: (context, value, _) {
        final raw = value.text.trim();
        // Do not treat loading indicators or placeholder strings as an ID.
        final available = RegExp(r'^[0-9]+(?: +[0-9]+)*$').hasMatch(raw);
        final display = available ? raw : 'ID indisponível';
        final blue = dark ? const Color(0xFF75BCFF) : const Color(0xFF075EE1);
        final fg = dark ? const Color(0xFFE9EEF5) : const Color(0xFF081B38);
        return Container(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 13),
          decoration: BoxDecoration(
            gradient: LinearGradient(
                colors: dark
                    ? [const Color(0xFF102B4A), const Color(0xFF163958)]
                    : [const Color(0xFFE2EFFD), const Color(0xFFEAF5FF)]),
            border: Border.all(
                color:
                    dark ? const Color(0xFF367AC1) : const Color(0xFF9AC7FA)),
            borderRadius: BorderRadius.circular(16),
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              LayoutBuilder(builder: (context, constraints) {
                final compact = constraints.maxWidth < 340;
                final number = SelectableText(display,
                    key: const ValueKey('fa-support-live-id'),
                    textAlign: TextAlign.center,
                    style: TextStyle(
                        color: fg,
                        fontSize: available ? (compact ? 26 : 41) : 19,
                        fontWeight: FontWeight.w800,
                        height: 1.10));
                final copy = Material(
                  color:
                      dark ? const Color(0xFF204970) : const Color(0xFFF7FBFF),
                  elevation: 2,
                  shadowColor: const Color(0xFF0B1C35).withOpacity(.25),
                  borderRadius: BorderRadius.circular(11),
                  child: SizedBox.square(
                    key: const ValueKey('fa-support-copy-square'),
                    dimension: 48,
                    child: IconButton(
                      tooltip: 'Copiar ID',
                      onPressed: available && !_copying ? () => _copy(raw) : null,
                      padding: EdgeInsets.zero,
                      alignment: Alignment.center,
                      iconSize: compact ? 24 : 30,
                      icon: Icon(Icons.copy_outlined,
                          color: available && !_copying ? blue : Colors.grey),
                    ),
                  ),
                );
                return Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.center,
                      children: [
                        Icon(Icons.monitor_outlined,
                            color: blue, size: compact ? 23 : 29),
                        SizedBox(width: compact ? 9 : 12),
                        Expanded(
                            child: Text('Seu ID de acesso',
                                style: TextStyle(
                                    color: fg,
                                    fontSize: compact ? 15 : 19,
                                    fontWeight: FontWeight.w700))),
                        Tooltip(
                          message:
                              'Informe este ID somente ao técnico autorizado. O ID não é uma senha.',
                          child: Icon(Icons.info_outline,
                              color: blue.withOpacity(.8), size: 21),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.center,
                      children: [
                        Expanded(
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                                horizontal: 5, vertical: 8),
                            decoration: BoxDecoration(
                              color: dark
                                  ? const Color(0xFF20466B)
                                  : const Color(0xFFD6E9FA),
                              borderRadius: BorderRadius.circular(10),
                            ),
                            child: number,
                          ),
                        ),
                        SizedBox(width: compact ? 6 : 12),
                        Container(
                            width: 1, height: 40, color: blue.withOpacity(.30)),
                        SizedBox(width: compact ? 6 : 12),
                        copy,
                      ],
                    ),
                  ],
                );
              }),
              if (_feedback != null && _feedbackId == raw)
                Semantics(
                    liveRegion: true,
                    child: Text(_feedback!,
                        style: Theme.of(context).textTheme.bodySmall)),
            ],
          ),
        );
      },
    );
  }
}

/// Production actions remain disabled unless configured by the integration.
class FaSupportActions extends StatelessWidget {
  const FaSupportActions({
    super.key,
    this.onRequestSupport,
    this.onSchedule,
    this.onUpdate,
  });

  final VoidCallback? onRequestSupport;
  final VoidCallback? onSchedule;
  final VoidCallback? onUpdate;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      mainAxisSize: MainAxisSize.min,
      children: [
        FilledButton.icon(
          onPressed: onRequestSupport,
          icon: const Icon(Icons.headset_mic_outlined),
          label: const Text('Solicitar atendimento'),
        ),
        const SizedBox(height: 8),
        OutlinedButton.icon(
          onPressed: onSchedule,
          icon: const Icon(Icons.chat_outlined),
          label: const Text('Agendar pelo WhatsApp'),
        ),
        const SizedBox(height: 8),
        TextButton.icon(
          onPressed: onUpdate,
          icon: const Icon(Icons.system_update_alt),
          label: const Text('Verificar atualizações'),
        ),
        if (onRequestSupport == null || onSchedule == null || onUpdate == null)
          Text('Recursos ainda não configurados estão desabilitados.',
              style: Theme.of(context).textTheme.bodySmall),
      ],
    );
  }
}
