#ifndef JK2MVPLUS_WARDROBE_SKIN_H
#define JK2MVPLUS_WARDROBE_SKIN_H

// Wardrobe identifiers are carried in the standard JK2 model userinfo field.
struct WardrobeSkin {
	int face, head, eyewear, earrings, top, legs, shoes, accessory;
};

inline bool Wardrobe_ParseSkin(const char *path, WardrobeSkin &result)
{
	static const char prefix[] = "models/players/reborn/model_w";
	constexpr int prefixLength = sizeof(prefix) - 1;
	static const int counts[] = {3, 5, 3, 3, 4, 5, 4, 3};
	if (!path || Q_stricmpn(path, prefix, prefixLength) ||
	    strlen(path) != prefixLength + 8 + 5 ||
	    Q_stricmp(path + prefixLength + 8, ".skin"))
		return false;

	int values[8];
	for (int i = 0; i < 8; ++i) {
		values[i] = path[prefixLength + i] - '0';
		if (values[i] < 0 || values[i] >= counts[i])
			return false;
	}
	result = {values[0], values[1], values[2], values[3],
	          values[4], values[5], values[6], values[7]};
	return true;
}
#endif
