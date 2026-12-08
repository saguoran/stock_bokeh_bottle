% rebase("_base.tpl", title="Test overlay")
% include("_overlay")
<p>• Compiler Directives (#pragma): Instructions in languages like C and C++ that pass compiler-specific or platform-specific options without changing program logic (for example, #pragma once to prevent duplicate header inclusion or struct packing controls). Users on Stack Overflow agree that the term comes from "pragmatic information" passed to the compiler.
• SQLite PRAGMA Statements: Commands specific to SQLite used to read internal metadata or change library settings (such as journal modes, cache size, or foreign keys). Unknown pragmas are silently ignored rather than raising an error.</p>
<script> 
    document.getElementById("overlay").removeAttribute("disabled", "");
    </script>