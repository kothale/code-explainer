const EXAMPLES = {
  python: `def find_duplicates(items):
    duplicates = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j] and items[i] not in duplicates:
                duplicates.append(items[i])
    return duplicates
`,
  javascript: `function countWords(text) {
  const counts = {};
  for (const word of text.split(" ")) {
    if (counts[word]) {
      counts[word] = counts[word] + 1;
    } else {
      counts[word] = 1;
    }
  }
  return counts;
}
`,
};

const find = (id) => document.getElementById(id);

// textContent is used everywhere so pasted code can never run as HTML.
function createElement(tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  return element;
}

async function callApi(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) {
    const message = typeof data.detail === "string" ? data.detail : "Please check your input.";
    throw new Error(message);
  }
  return data;
}

function showStatus(message, isError = false) {
  find("status").textContent = message;
  find("status").className = isError ? "error" : "";
}

// Turn `name` into <code>name</code>.
function showTextWithCode(element, text) {
  const pieces = text.split("`");
  element.replaceChildren(
    ...pieces.map((piece, index) => createElement(index % 2 ? "code" : "span", piece))
  );
}

function showBlocks(code, blocks) {
  const lines = code.replace(/\n$/, "").split("\n").map((text, index) => {
    const number = index + 1;
    const around = blocks.filter((b) => b.start_line <= number && number <= b.end_line);
    const innermost = around.at(-1);
    const line = createElement("span", "", innermost ? `line ${innermost.kind}` : "line");
    line.append(createElement("span", number, "number"), text || " ");
    return line;
  });
  find("highlighted").replaceChildren(...lines);

  const kinds = [...new Set(blocks.map((block) => block.kind))];
  find("legend").replaceChildren(
    ...kinds.map((kind) => createElement("span", kind.replace("_", " "), kind))
  );

  find("blocks").replaceChildren(
    ...blocks.map((block) => {
      const title = `${block.kind.replace("_", " ")} ${block.name || ""}`.trim();
      const label = `${title} (lines ${block.start_line}-${block.end_line}): `;
      const button = createElement("button", "", block.kind);
      const description = createElement("span");
      showTextWithCode(description, block.description);
      button.type = "button";
      button.append(createElement("strong", label), description);
      button.onclick = () =>
        lines.forEach((line, index) => {
          const isInside = block.start_line <= index + 1 && index + 1 <= block.end_line;
          line.classList.toggle("selected", isInside);
        });
      const item = createElement("li");
      item.append(button);
      return item;
    })
  );
}

function showDiff(diff) {
  const classes = { "+": "line added", "-": "line removed" };
  find("diff").hidden = diff.length === 0;
  find("diff").replaceChildren(
    ...diff.map((line) => createElement("span", line, classes[line[0]] || "line"))
  );
}

function showResult(item) {
  find("language").value = item.language;
  find("code").value = item.code;
  showTextWithCode(find("explanation"), item.explanation);
  find("warnings").replaceChildren(
    ...item.warnings.map((warning) => createElement("li", `Please check: ${warning}`))
  );
  showBlocks(item.code, item.blocks);
  showTextWithCode(find("time"), item.time_complexity);
  showTextWithCode(find("space"), item.space_complexity);
  showTextWithCode(find("optimization"), item.optimization_note);
  showDiff(item.diff);
  find("result").hidden = false;
}

async function loadHistory(activeId) {
  const items = await callApi("/api/explanations");
  const rows = items.map((item) => {
    const button = createElement("button", item.preview, item.id === activeId ? "active" : "");
    button.append(createElement("small", `#${item.id} ${item.language}`));
    button.onclick = () => openSnippet(item.id);
    const row = createElement("li");
    row.append(button);
    return row;
  });
  find("history").replaceChildren(
    ...(rows.length ? rows : [createElement("li", "No snippets yet.")])
  );
}

async function openSnippet(id) {
  try {
    showResult(await callApi(`/api/explanations/${id}`));
    showStatus("");
    await loadHistory(id);
  } catch (error) {
    showStatus(error.message, true);
  }
}

find("example").onclick = () => {
  find("code").value = EXAMPLES[find("language").value];
};

find("form").onsubmit = async (event) => {
  event.preventDefault();
  find("submit").disabled = true;
  find("result").hidden = true;
  showStatus("Reading and explaining your code...");
  try {
    const item = await callApi("/api/explanations", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ language: find("language").value, code: find("code").value }),
    });
    showResult(item);
    showStatus("");
    await loadHistory(item.id);
  } catch (error) {
    showStatus(error.message, true);
  } finally {
    find("submit").disabled = false;
  }
};

loadHistory().catch((error) => showStatus(error.message, true));
