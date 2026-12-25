"""Apply checked, source-only adaptations to the preserved Python producers.

The historical copies remain unchanged in Git. Both initializers record the
adapted script digests before execution. No generated Java is edited.
"""


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Missing or ambiguous producer anchor: ' + old)
    return text.replace(old, new)


def replace_block(text, start, stop, replacement):
    if text.count(start) != 1 or text.count(stop) != 1 or text.index(stop) <= text.index(start):
        raise ValueError('Missing or ambiguous producer block: ' + start)
    return text[:text.index(start)] + replacement + text[text.index(stop):]


def adapt(name, text):
    """Only called for the two wrapper producer directories."""
    if name == 'codegen_one.py':
        text = replace_once(text,
            "status.write_text(json.dumps({'files':files,'diagnostics':generator.get_error_message(),"
            "'success':bool(files)},indent=2))",
            "from generation_check import save_generation\n"
            "save_generation(dest, status, files, generator.get_error_message())")
    elif name in ('prepare_e1.py', 'prepare.py'):
        android = name == 'prepare_e1.py'
        indent = '        ' if android else '    '
        text = replace_block(text, indent + 'p=run([PYTHON,',
                             '        records.append(row)' if android else '    rows.append(row)',
                             indent + 'generate(row, folder, ROOT, PYTHON, run)\n')
        if android:
            # The original copy would replace our frozen generator after staging.
            text = replace_once(text, "    shutil.copyfile(OLD/'scripts/codegen_one.py',ROOT/'scripts/codegen_one.py')\n", '')
            text = replace_block(text, '    base_source=', '    print(json.dumps(',
                                 "    finish_generation(records, ROOT/experiment/'static-results.json', save)\n")
        else:
            text = replace_block(text, 'for r in rows:', 'print(json.dumps(',
                                 "finish_generation(rows, ROOT/'static-results.json', save, paired=True)\n")
        text = 'from generation_check import generate, finish_generation\n' + text
    elif name in ('build_android.py', 'build.py'):
        android = name == 'build_android.py'
        if android:
            text = replace_once(text, "deps+=list((ROOT/'prerequisites/extra-jars')",
                                "deps+=sorted((ROOT/'prerequisites/extra-jars')")
        variants = "ROOT/args.experiment/'variants'" if android else "ROOT/'variants'"
        indent = '    ' if android else ''
        text = replace_once(text, "'static-results.json').read_text());results=[]",
                            "'static-results.json').read_text());results=[]\n"
                            f'{indent}require_build_inputs(rows, {variants})')
        text = 'from generation_check import require_build_inputs\n' + text
    elif name in ('run_android.py', 'run.py'):
        indent = '        ' if name == 'run_android.py' else '  '
        text = replace_once(text, 'adb=ROOT/', 'from adb_completion import checked_device_run\n'
                            'run = checked_device_run(run)\nadb=ROOT/')
        anchor = "run([*prefix,'shell','run-as',package,'rm'"
        text = replace_once(text, anchor, "stage='clear_previous_evidence'\n" + indent + anchor)
        if name == 'run.py':
            text += "\nif any('harness_exception' in item for item in results):\n    raise SystemExit('Incomplete P2 collection')\n"
    compile(text, name, 'exec')
    return text
