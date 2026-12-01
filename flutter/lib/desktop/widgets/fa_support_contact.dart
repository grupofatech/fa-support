import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';

enum FaSupportContactKind { request, schedule }

/// Institutional channel already used by F A Tecnologia's landing page.
const faSupportWhatsApp = '5564992608307';

Uri faSupportContactUri(FaSupportContactKind kind, String id, String details) {
  final subject = kind == FaSupportContactKind.request
      ? 'Gostaria de solicitar atendimento remoto da F A Tecnologia.'
      : 'Gostaria de agendar um atendimento remoto da F A Tecnologia.';
  final cleanId = id.trim();
  final validId = RegExp(r'^[0-9]+(?: +[0-9]+)*$').hasMatch(cleanId);
  final lines = [
    'Olá! $subject',
    if (validId) 'ID do F A Support: $cleanId',
    if (details.trim().isNotEmpty)
      '${kind == FaSupportContactKind.request ? "Descrição" : "Horário de preferência"}: ${details.trim()}',
  ];
  return Uri.https('wa.me', '/$faSupportWhatsApp', {'text': lines.join('\n')});
}

Future<void> showFaSupportContact(
    BuildContext context, FaSupportContactKind kind, String id) {
  return showDialog<void>(
    context: context,
    builder: (_) => _ContactDialog(kind: kind, id: id),
  );
}

class _ContactDialog extends StatefulWidget {
  const _ContactDialog({required this.kind, required this.id});
  final FaSupportContactKind kind;
  final String id;

  @override
  State<_ContactDialog> createState() => _ContactDialogState();
}

class _ContactDialogState extends State<_ContactDialog> {
  final _details = TextEditingController();
  String? _feedback;
  bool _opening = false;
  bool get schedule => widget.kind == FaSupportContactKind.schedule;
  Uri get uri => faSupportContactUri(widget.kind, widget.id, _details.text);
  String get message => uri.queryParameters['text']!;

  @override
  void dispose() {
    _details.dispose();
    super.dispose();
  }

  Future<void> _open() async {
    if (_opening) return;
    setState(() {
      _opening = true;
      _feedback = null;
    });
    String feedback;
    try {
      final opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
      feedback = opened
          ? 'WhatsApp aberto. Confira a mensagem e envie por lá.'
          : 'Não foi possível abrir o WhatsApp. Copie a mensagem e tente manualmente.';
    } catch (_) {
      feedback =
          'Não foi possível abrir o WhatsApp. Copie a mensagem e tente manualmente.';
    }
    if (mounted)
      setState(() {
        _opening = false;
        _feedback = feedback;
      });
  }

  Future<void> _copy() async {
    try {
      await Clipboard.setData(ClipboardData(text: message));
      if (mounted) setState(() => _feedback = 'Mensagem copiada.');
    } catch (_) {
      if (mounted) setState(() => _feedback = 'Não foi possível copiar.');
    }
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
        title: Text(schedule ? 'Agendar atendimento' : 'Solicitar atendimento'),
        content: SizedBox(
          width: 440,
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('F A Tecnologia • (64) 99260-8307'),
                const SizedBox(height: 12),
                TextField(
                  controller: _details,
                  maxLength: 500,
                  maxLines: 2,
                  onChanged: (_) => setState(() => _feedback = null),
                  decoration: InputDecoration(
                    labelText: schedule
                        ? 'Dia e horário de preferência (opcional)'
                        : 'Como podemos ajudar? (opcional)',
                    border: const OutlineInputBorder(),
                  ),
                ),
                const SizedBox(height: 8),
                const Text('Confira a mensagem antes de continuar:',
                    style: TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 6),
                SelectableText(message),
                const SizedBox(height: 10),
                const Text(
                    'O envio será feito por você no WhatsApp. Não inclua senhas ou dados sensíveis. O atendimento ainda não estará confirmado.'),
                if (_feedback != null)
                  Padding(
                    padding: const EdgeInsets.only(top: 10),
                    child: Semantics(liveRegion: true, child: Text(_feedback!)),
                  ),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: const Text('Fechar')),
          TextButton(
              onPressed: _opening ? null : _copy,
              child: const Text('Copiar mensagem')),
          FilledButton(
              onPressed: _opening ? null : _open,
              child: const Text('Abrir WhatsApp')),
        ],
      );
}
