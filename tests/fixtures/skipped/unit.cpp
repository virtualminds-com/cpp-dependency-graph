// guarded.hpp is included here first, so when top.hpp includes it again the
// preprocessor skips it. Without -fshow-skipped-includes the top -> guarded
// edge would be invisible.
#include "guarded.hpp"
#include "top.hpp"

int main()
{
	return guarded_func() + top_func();
}
