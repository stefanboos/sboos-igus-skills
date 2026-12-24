"""Local fix to Anthropic's eval viewer page; see apply.py.

Upstream's Benchmark tab names skill, date, evals and runs per configuration,
but not the models, so the viewer does not say which models produced and
analyzed the numbers. This patch adds the executor and analyzer model from
the benchmark metadata to the tab's header. The aggregate_benchmark.py
patch in this folder writes both models into the metadata.

"""

TARGET = "anthropic-skill-creator/eval-viewer/viewer.html"

MODELS_UPSTREAM = '''      html += (metadata.runs_per_configuration || "?") + " runs per configuration";
'''

MODELS_PATCHED = '''      html += (metadata.runs_per_configuration || "?") + " runs per configuration";
      if (metadata.executor_model) html += " &mdash; Executor model: " + escapeHtml(metadata.executor_model);
      if (metadata.analyzer_model) html += " &mdash; Analyzer model: " + escapeHtml(metadata.analyzer_model);
'''

BLOCKS = [(MODELS_UPSTREAM, MODELS_PATCHED)]
