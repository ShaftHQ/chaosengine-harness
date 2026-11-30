"""Operation-boundary guards for push, remotes, deletes, and secret-bearing output.

Callers pass the real command and the project root. Approval is a file on disk,
not a boolean the caller asserts.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_PKG_DIR = Path(__file__).resolve().parent / "operation_boundary_pkg"
_PKG = "operation_boundary_pkg"
if _PKG not in sys.modules:
    _INIT = _PKG_DIR / "__init__.py"
    _SPEC = importlib.util.spec_from_file_location(
        _PKG,
        _INIT,
        submodule_search_locations=[str(_PKG_DIR)],
    )
    if _SPEC is None or _SPEC.loader is None:
        raise ImportError(_INIT)
    _MODULE = importlib.util.module_from_spec(_SPEC)
    _MODULE.__path__ = [str(_PKG_DIR)]
    sys.modules[_PKG] = _MODULE
    _SPEC.loader.exec_module(_MODULE)
    del _INIT, _SPEC, _MODULE
del _PKG_DIR, _PKG

from operation_boundary_pkg.parser import (
    _FORCE,
    _REMOTE_ADD,
    _DELETE,
    _DELETE_CODE,
    _DELETE_CHECK_INVOCATION,
    _PUSH,
    _FORCE_WORD,
    _ASSIGN,
    _BURIED_ASSIGN,
    _APPROVE_ONLY,
    _UNSAFE_ARG,
    _normalized,
    _shell_statements,
    _GIT_VALUE_FLAGS,
    _WRAPPER_COMMANDS,
    _SHELL_COMMANDS,
    _WRAPPER_VALUE_FLAGS,
    _COMMAND_STRING_FLAGS,
    _EXTRA_VALUE_FLAGS,
    _SHELL_SYNTAX,
    _SIMPLE_ASSIGN,
    _command_basename,
    _shell_c_flag,
    _strip_heredoc_closer,
    _skip_redirection,
    _command_words,
    _embedded_code,
    _SHORT_VALUE,
    _SHORT_COMMAND,
    _env_split_words,
    _env_script_is_push,
    _short_option,
    _head_is_git_push,
    _has_git_push,
    _unquoted_code,
    _strip_unquoted_comment,
    _hash_starts_comment,
    _escaped,
    _skip_line_body,
    _comment_is_open,
    _heredoc_delimiter,
    _advance_past_heredoc,
    _consume_heredoc,
    _matching_brace,
    _scan_braces,
    _continued_dollar,
    _keep_assignment_flag,
    _fold_command_syntax,
    _is_approve_invocation,
    _command_pieces,
)

from operation_boundary_pkg.policy import (
    _load,
    _rules,
    _pdca,
    _approval_root,
    _collapsed_force,
    force_push_block,
    force_push_hint,
    _shell_tokens,
    _checked_out_branch,
    _absolute_git_path,
    _git_dir_and_common,
    _linked_worktree_checkout,
    _DIRECTORY_COMMANDS,
    _dynamic_path,
    _directory_operand,
    _leading_directory,
    _head_push_pairs,
    head_destination_block,
    private_remote_block,
    _exemption_is_unsafe,
    relayed_delete_block,
    secret_failures,
    _STAGE,
    _STAGE_FLAG,
    _EMPTY_TREE,
    _REMOTE_BRANCH_FALLBACKS,
    stage_of_command,
    _pdca_dir,
    _replay_events,
    record_stage_event,
    observe_commands,
    _B64_WS_RUN,
    _base64_whitespace_blobs,
    _output_has_guarded_secret,
    output_secret_block,
    _git,
    _remote_candidates,
    _remote_base,
    _outgoing_base,
    _added_diff_text,
    committed_secret_failures,
    pdca_push_failures,
    _summary_stage_hits,
    _pdca_stage_hits,
    command_blocks,
    _watcher_loop_failures,
    disk_blocks,
)

