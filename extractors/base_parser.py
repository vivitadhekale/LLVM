from clang import cindex


class BaseParser:

    def __init__(self, libclang_path):
        cindex.Config.set_library_file(libclang_path)
        self.index = cindex.Index.create()

    def parse(self, file_path):
        return self.index.parse(file_path, args=["-std=c++17"])