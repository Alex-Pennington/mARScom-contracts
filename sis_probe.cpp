// Exercise Phoenix's stream reader and Greybeard's node codec on the same bytes.
#include "s5066.h"
#include "s5066_sis.h"
#include <cstdio>
#include <stdexcept>

using namespace pna::s5066;

void check(const char* name, const std::string& frame, bool controller_only = false) {
    Reader stream;
    Prim prim;
    if (!stream.feed(frame.substr(0, 4)).empty()) throw std::runtime_error(name);
    auto bodies = stream.feed(frame.substr(4));
    if (bodies.size() != 1 || !parse(bodies.front(), prim)) throw std::runtime_error(name);
    if (!controller_only) {
        std::vector<uint8_t> bytes(frame.begin(), frame.end());
        auto decoded = gale::s5066::decode(bytes.data() + 5, bytes.size() - 5);
        if (!decoded || gale::s5066::encode(*decoded) != bytes) throw std::runtime_error(name);
    }
    printf("%s ", name);
    for (unsigned char b : frame) printf("%02x", b);
    puts("");
}

int main() {
    check("bind_request", bind_request(3, 0, {}));
    check("bind_accepted", bind_accepted(3, 2048));
    check("bind_rejected", bind_rejected(3));
    check("unbind_request", unbind_request());
    check("unbind_indication", unbind_indication(1));
    check("keep_alive", keep_alive());
    check("unidata_request", unidata_request(2, 3, 0x102, {}, 60, "hi"));
    check("unidata_indication", unidata_indication(2, 3, 0x102, 1, 3, 0x103, "hi"));
    check("unidata_confirm", unidata_confirm(3, 0x102, "hi"));
    check("unidata_rejected", unidata_rejected(1, 3, 0x102, "hi"));
    check("local_sent", local_sent("hi"), true);
}
