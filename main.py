from extractors.base_parser import BaseParser
from extractors.function_extractor import FunctionExtractor
from extractors.class_extractor import ClassExtractor
from extractors.variable_extractor import VariableExtractor
from extractors.include_extractor import IncludeExtractor
from extractors.callgraph_extractor import CallGraphExtractor
from extractors.inheritance_extractor import InheritanceExtractor
from extractors.template_extractor import TemplateExtractor
from extractors.namespace_extractor import NamespaceExtractor
from db.print_db import DBPrinter
from db.db_manager import DBManager
import os
from analysis.severity_calculator import SeverityCalculator

LIBCLANG_PATH = "C:/Program Files/LLVM/bin/libclang.dll"

parser = BaseParser(LIBCLANG_PATH)
db = DBManager("ast_data.db")


def process_repo(repo_path, repo_name):

    print(f"\nProcessing {repo_name}")
    repo_id = db.insert_repository(repo_name)

    for file in os.listdir(repo_path):
        if file.endswith(".cpp"):
            file_path = os.path.join(repo_path, file)
            tu = parser.parse(file_path)

            functions = FunctionExtractor().analyze(tu)
            classes = ClassExtractor().analyze(tu)
            variables = VariableExtractor().analyze(tu)
            includes = IncludeExtractor().analyze(tu)
            calls = CallGraphExtractor().analyze(tu)
            inheritance = InheritanceExtractor().analyze(tu)
            templates = TemplateExtractor().analyze(tu)
            namespaces = NamespaceExtractor().analyze(tu)

            db.insert_many("functions", repo_id, functions)
            db.insert_many("classes", repo_id, classes)
            db.insert_many("variables", repo_id, variables)
            db.insert_many("includes", repo_id, includes)
            db.insert_many("function_calls", repo_id, calls)
            db.insert_many("inheritance", repo_id, inheritance)
            db.insert_many("templates", repo_id, templates)
            db.insert_many("namespaces", repo_id, namespaces)
            SeverityCalculator(db.conn).compute(repo_id)


if __name__ == "__main__":

    process_repo("repo1", "repo1")
    process_repo("repo2", "repo2")

    print("\nExtraction Completed and Saved to SQLite DB")
    printer = DBPrinter("ast_data.db")
    printer.print_all()
    printer.print_severity()