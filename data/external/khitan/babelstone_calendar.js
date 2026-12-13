// Source : <https://www.babelstone.co.uk/Calendar/calendar.js>
// Encoding: UTF-8
// For use by :
//	"Today's Date in Old Mandarin (Phags-pa script)" at <https://www.babelstone.co.uk/Calendar/OldMandarin.html>
//	"Today's Date in Middle Mongolian (Phags-pa script)" at <https://www.babelstone.co.uk/Calendar/MiddleMongolian.html>
//	"Today's Date in Manchu" at <https://www.babelstone.co.uk/Calendar/Manchu.html>
//	"Today's Date in Jurchen" at <https://www.babelstone.co.uk/Calendar/Jurchen.html>
//	"Today's Date in Khitan (Khitan Large Script)" at <https://www.babelstone.co.uk/Calendar/KhitanLarge.html>
//	"Today's Date in Khitan (Khitan Small Script)" at <https://www.babelstone.co.uk/Calendar/KhitanSmall.html>
//	"Today's Date in Tangut" at <https://www.babelstone.co.uk/Calendar/Tangut.html>
// Title : calendar.js
// Description: Calculates Chinese lunisolar calendar data for a given Gregorian date between 1901-01-01 and 2100-12-31, and sets the date information in the following languages and scripts on the calling page. Manchu and Phags-pa scripts should display correctly with IE8+ or Google Chrome on Windows 7 or later, but may not be displayed in vertical orientation and/or characters may be rendered as boxes on other browsers and/or operating systems.
//	Old Mandarin (Phags-pa script): Unicode Phags-pa characters with my transliteration on mouseover.
//	Middle Mongolian (Phags-pa script): Unicode Phags-pa characters with my transliteration on mouseover.
// 	Manchu: Unicode Manchu characters with Möllendorff transliterations on mouseover.
// 	Jurchen: Glyph images from a Jurchen font created by Jing Yongshi, named according to the head entry position in Jin Qizong's 1984 Jurchen dictionary, with Jin Qizong's reconstructed readings on mouseover.
// 	Khitan large script: Glyph images from a Khitan large script font created by Andrew West, named according to their PUA codepoint values, with English meanings on mouseover.
// 	Khitan small script: Unicode characters, with reconstructed readings and/or English meanings on mouseover.
//	Tangut: Unicode characters displayed using the Tangut Yinchuan font, with phonetic transcriptions by Marc Miyake (see http://www.amritas.com/150207.htm#02012357) on mouseover
// Usage:
//	If no parameters are passed to the page it will use the current date and time
//	To set a specific date and/or time pass any combination of "year", "month", "day" and "hour" parameters (all optional), e.g.
//	https://www.babelstone.co.uk/Calendar/Manchu.html?year=1985&month=2&day=20&hour=12
// Author : Andrew West
// Date Created : 2013-02-28
// Last Modified : 2022-09-05
// 

// Creative Commons Licence:
// CC BY-SA 3.0 <http://creativecommons.org/licenses/by-sa/3.0/>
// calendar.js by Andrew West is licensed under a Creative Commons Attribution-ShareAlike 3.0 Unported License

// Calendar limits
var FirstYear = 1901;	// From 1st January 1901
var LastYear = 2100;	// To 31st December 2100
var TotalYears = 200;	// In total 200 years inclusive

// Base indices for cyclical year, month and day cycles
var BaseCyclicalYear = 36;		// 1900 (including the start of 1901) is a 庚子 year (37th year of 60 year cycle = zero-based index of 36)
var BaseCyclicalMonth = 24;		// 1st January 1901 is a 戊子 month (25th month of 60 month cycle = zero-based index of 24)
var CyclicalDayFor1901 = 15;	// 1st January 1901 is a 己卯 day (16th day of 60 day cycle = zero-based index of 15)
var CyclicalDayFor2000 = 54;	// 1st January 2000 is a 戊午 day (55th day of 60 day cycle = zero-based index of 54)
var DayOfWeekFor1901 = 1;		// 1st January 1901 is a Tuesday (zero-based index of 1)
var DayOfWeekFor2000 = 5;		// 1st January 2000 is a Saturday (zero-based index of 5)

// Total number of lunar months between 1901 and 2100 inclusively
var TotalLunarMonths = 2476;

// Array of date correspondences for each lunar month from 1901 to 2100
// Element 1 = Lunar year offset (0..2475)
// Element 2 = Lunar month (1..12, with 0 for intercalary month that repeats previous month number)
// Element 3 = Gregorian year of the first day of the corresponding lunar month
// Element 4 = Gregorian month of the first day of the corresponding lunar month
// Element 5 = Gregorian day of the first day of the corresponding lunar month
var LunarMonths = new Array( TotalLunarMonths );
LunarMonths[0] = [ 0, 11, 1900, 12, 22 ];
LunarMonths[1] = [ 0, 12, 1901, 1, 20 ];
LunarMonths[2] = [ 1, 1, 1901, 2, 19 ];
LunarMonths[3] = [ 1, 2, 1901, 3, 20 ];
LunarMonths[4] = [ 1, 3, 1901, 4, 19 ];
LunarMonths[5] = [ 1, 4, 1901, 5, 18 ];
LunarMonths[6] = [ 1, 5, 1901, 6, 16 ];
LunarMonths[7] = [ 1, 6, 1901, 7, 16 ];
LunarMonths[8] = [ 1, 7, 1901, 8, 14 ];
LunarMonths[9] = [ 1, 8, 1901, 9, 13 ];
LunarMonths[10] = [ 1, 9, 1901, 10, 12 ];
LunarMonths[11] = [ 1, 10, 1901, 11, 11 ];
LunarMonths[12] = [ 1, 11, 1901, 12, 11 ];
LunarMonths[13] = [ 1, 12, 1902, 1, 10 ];
LunarMonths[14] = [ 2, 1, 1902, 2, 8 ];
LunarMonths[15] = [ 2, 2, 1902, 3, 10 ];
LunarMonths[16] = [ 2, 3, 1902, 4, 8 ];
LunarMonths[17] = [ 2, 4, 1902, 5, 8 ];
LunarMonths[18] = [ 2, 5, 1902, 6, 6 ];
LunarMonths[19] = [ 2, 6, 1902, 7, 5 ];
LunarMonths[20] = [ 2, 7, 1902, 8, 4 ];
LunarMonths[21] = [ 2, 8, 1902, 9, 2 ];
LunarMonths[22] = [ 2, 9, 1902, 10, 2 ];
LunarMonths[23] = [ 2, 10, 1902, 10, 31 ];
LunarMonths[24] = [ 2, 11, 1902, 11, 30 ];
LunarMonths[25] = [ 2, 12, 1902, 12, 30 ];
LunarMonths[26] = [ 3, 1, 1903, 1, 29 ];
LunarMonths[27] = [ 3, 2, 1903, 2, 27 ];
LunarMonths[28] = [ 3, 3, 1903, 3, 29 ];
LunarMonths[29] = [ 3, 4, 1903, 4, 27 ];
LunarMonths[30] = [ 3, 5, 1903, 5, 27 ];
LunarMonths[31] = [ 3, 0, 1903, 6, 25 ];
LunarMonths[32] = [ 3, 6, 1903, 7, 24 ];
LunarMonths[33] = [ 3, 7, 1903, 8, 23 ];
LunarMonths[34] = [ 3, 8, 1903, 9, 21 ];
LunarMonths[35] = [ 3, 9, 1903, 10, 20 ];
LunarMonths[36] = [ 3, 10, 1903, 11, 19 ];
LunarMonths[37] = [ 3, 11, 1903, 12, 19 ];
LunarMonths[38] = [ 3, 12, 1904, 1, 17 ];
LunarMonths[39] = [ 4, 1, 1904, 2, 16 ];
LunarMonths[40] = [ 4, 2, 1904, 3, 17 ];
LunarMonths[41] = [ 4, 3, 1904, 4, 16 ];
LunarMonths[42] = [ 4, 4, 1904, 5, 15 ];
LunarMonths[43] = [ 4, 5, 1904, 6, 14 ];
LunarMonths[44] = [ 4, 6, 1904, 7, 13 ];
LunarMonths[45] = [ 4, 7, 1904, 8, 11 ];
LunarMonths[46] = [ 4, 8, 1904, 9, 10 ];
LunarMonths[47] = [ 4, 9, 1904, 10, 9 ];
LunarMonths[48] = [ 4, 10, 1904, 11, 7 ];
LunarMonths[49] = [ 4, 11, 1904, 12, 7 ];
LunarMonths[50] = [ 4, 12, 1905, 1, 6 ];
LunarMonths[51] = [ 5, 1, 1905, 2, 4 ];
LunarMonths[52] = [ 5, 2, 1905, 3, 6 ];
LunarMonths[53] = [ 5, 3, 1905, 4, 5 ];
LunarMonths[54] = [ 5, 4, 1905, 5, 4 ];
LunarMonths[55] = [ 5, 5, 1905, 6, 3 ];
LunarMonths[56] = [ 5, 6, 1905, 7, 3 ];
LunarMonths[57] = [ 5, 7, 1905, 8, 1 ];
LunarMonths[58] = [ 5, 8, 1905, 8, 30 ];
LunarMonths[59] = [ 5, 9, 1905, 9, 29 ];
LunarMonths[60] = [ 5, 10, 1905, 10, 28 ];
LunarMonths[61] = [ 5, 11, 1905, 11, 27 ];
LunarMonths[62] = [ 5, 12, 1905, 12, 26 ];
LunarMonths[63] = [ 6, 1, 1906, 1, 25 ];
LunarMonths[64] = [ 6, 2, 1906, 2, 23 ];
LunarMonths[65] = [ 6, 3, 1906, 3, 25 ];
LunarMonths[66] = [ 6, 4, 1906, 4, 24 ];
LunarMonths[67] = [ 6, 0, 1906, 5, 23 ];
LunarMonths[68] = [ 6, 5, 1906, 6, 22 ];
LunarMonths[69] = [ 6, 6, 1906, 7, 21 ];
LunarMonths[70] = [ 6, 7, 1906, 8, 20 ];
LunarMonths[71] = [ 6, 8, 1906, 9, 18 ];
LunarMonths[72] = [ 6, 9, 1906, 10, 18 ];
LunarMonths[73] = [ 6, 10, 1906, 11, 16 ];
LunarMonths[74] = [ 6, 11, 1906, 12, 16 ];
LunarMonths[75] = [ 6, 12, 1907, 1, 14 ];
LunarMonths[76] = [ 7, 1, 1907, 2, 13 ];
LunarMonths[77] = [ 7, 2, 1907, 3, 14 ];
LunarMonths[78] = [ 7, 3, 1907, 4, 13 ];
LunarMonths[79] = [ 7, 4, 1907, 5, 12 ];
LunarMonths[80] = [ 7, 5, 1907, 6, 11 ];
LunarMonths[81] = [ 7, 6, 1907, 7, 10 ];
LunarMonths[82] = [ 7, 7, 1907, 8, 9 ];
LunarMonths[83] = [ 7, 8, 1907, 9, 8 ];
LunarMonths[84] = [ 7, 9, 1907, 10, 7 ];
LunarMonths[85] = [ 7, 10, 1907, 11, 6 ];
LunarMonths[86] = [ 7, 11, 1907, 12, 5 ];
LunarMonths[87] = [ 7, 12, 1908, 1, 4 ];
LunarMonths[88] = [ 8, 1, 1908, 2, 2 ];
LunarMonths[89] = [ 8, 2, 1908, 3, 3 ];
LunarMonths[90] = [ 8, 3, 1908, 4, 1 ];
LunarMonths[91] = [ 8, 4, 1908, 4, 30 ];
LunarMonths[92] = [ 8, 5, 1908, 5, 30 ];
LunarMonths[93] = [ 8, 6, 1908, 6, 29 ];
LunarMonths[94] = [ 8, 7, 1908, 7, 28 ];
LunarMonths[95] = [ 8, 8, 1908, 8, 27 ];
LunarMonths[96] = [ 8, 9, 1908, 9, 25 ];
LunarMonths[97] = [ 8, 10, 1908, 10, 25 ];
LunarMonths[98] = [ 8, 11, 1908, 11, 24 ];
LunarMonths[99] = [ 8, 12, 1908, 12, 23 ];
LunarMonths[100] = [ 9, 1, 1909, 1, 22 ];
LunarMonths[101] = [ 9, 2, 1909, 2, 20 ];
LunarMonths[102] = [ 9, 0, 1909, 3, 22 ];
LunarMonths[103] = [ 9, 3, 1909, 4, 20 ];
LunarMonths[104] = [ 9, 4, 1909, 5, 19 ];
LunarMonths[105] = [ 9, 5, 1909, 6, 18 ];
LunarMonths[106] = [ 9, 6, 1909, 7, 17 ];
LunarMonths[107] = [ 9, 7, 1909, 8, 16 ];
LunarMonths[108] = [ 9, 8, 1909, 9, 14 ];
LunarMonths[109] = [ 9, 9, 1909, 10, 14 ];
LunarMonths[110] = [ 9, 10, 1909, 11, 13 ];
LunarMonths[111] = [ 9, 11, 1909, 12, 13 ];
LunarMonths[112] = [ 9, 12, 1910, 1, 11 ];
LunarMonths[113] = [ 10, 1, 1910, 2, 10 ];
LunarMonths[114] = [ 10, 2, 1910, 3, 11 ];
LunarMonths[115] = [ 10, 3, 1910, 4, 10 ];
LunarMonths[116] = [ 10, 4, 1910, 5, 9 ];
LunarMonths[117] = [ 10, 5, 1910, 6, 7 ];
LunarMonths[118] = [ 10, 6, 1910, 7, 7 ];
LunarMonths[119] = [ 10, 7, 1910, 8, 5 ];
LunarMonths[120] = [ 10, 8, 1910, 9, 4 ];
LunarMonths[121] = [ 10, 9, 1910, 10, 3 ];
LunarMonths[122] = [ 10, 10, 1910, 11, 2 ];
LunarMonths[123] = [ 10, 11, 1910, 12, 2 ];
LunarMonths[124] = [ 10, 12, 1911, 1, 1 ];
LunarMonths[125] = [ 11, 1, 1911, 1, 30 ];
LunarMonths[126] = [ 11, 2, 1911, 3, 1 ];
LunarMonths[127] = [ 11, 3, 1911, 3, 30 ];
LunarMonths[128] = [ 11, 4, 1911, 4, 29 ];
LunarMonths[129] = [ 11, 5, 1911, 5, 28 ];
LunarMonths[130] = [ 11, 6, 1911, 6, 26 ];
LunarMonths[131] = [ 11, 0, 1911, 7, 26 ];
LunarMonths[132] = [ 11, 7, 1911, 8, 24 ];
LunarMonths[133] = [ 11, 8, 1911, 9, 22 ];
LunarMonths[134] = [ 11, 9, 1911, 10, 22 ];
LunarMonths[135] = [ 11, 10, 1911, 11, 21 ];
LunarMonths[136] = [ 11, 11, 1911, 12, 20 ];
LunarMonths[137] = [ 11, 12, 1912, 1, 19 ];
LunarMonths[138] = [ 12, 1, 1912, 2, 18 ];
LunarMonths[139] = [ 12, 2, 1912, 3, 19 ];
LunarMonths[140] = [ 12, 3, 1912, 4, 17 ];
LunarMonths[141] = [ 12, 4, 1912, 5, 17 ];
LunarMonths[142] = [ 12, 5, 1912, 6, 15 ];
LunarMonths[143] = [ 12, 6, 1912, 7, 14 ];
LunarMonths[144] = [ 12, 7, 1912, 8, 13 ];
LunarMonths[145] = [ 12, 8, 1912, 9, 11 ];
LunarMonths[146] = [ 12, 9, 1912, 10, 10 ];
LunarMonths[147] = [ 12, 10, 1912, 11, 9 ];
LunarMonths[148] = [ 12, 11, 1912, 12, 9 ];
LunarMonths[149] = [ 12, 12, 1913, 1, 7 ];
LunarMonths[150] = [ 13, 1, 1913, 2, 6 ];
LunarMonths[151] = [ 13, 2, 1913, 3, 8 ];
LunarMonths[152] = [ 13, 3, 1913, 4, 7 ];
LunarMonths[153] = [ 13, 4, 1913, 5, 6 ];
LunarMonths[154] = [ 13, 5, 1913, 6, 5 ];
LunarMonths[155] = [ 13, 6, 1913, 7, 4 ];
LunarMonths[156] = [ 13, 7, 1913, 8, 2 ];
LunarMonths[157] = [ 13, 8, 1913, 9, 1 ];
LunarMonths[158] = [ 13, 9, 1913, 9, 30 ];
LunarMonths[159] = [ 13, 10, 1913, 10, 29 ];
LunarMonths[160] = [ 13, 11, 1913, 11, 28 ];
LunarMonths[161] = [ 13, 12, 1913, 12, 27 ];
LunarMonths[162] = [ 14, 1, 1914, 1, 26 ];
LunarMonths[163] = [ 14, 2, 1914, 2, 25 ];
LunarMonths[164] = [ 14, 3, 1914, 3, 27 ];
LunarMonths[165] = [ 14, 4, 1914, 4, 25 ];
LunarMonths[166] = [ 14, 5, 1914, 5, 25 ];
LunarMonths[167] = [ 14, 0, 1914, 6, 23 ];
LunarMonths[168] = [ 14, 6, 1914, 7, 23 ];
LunarMonths[169] = [ 14, 7, 1914, 8, 21 ];
LunarMonths[170] = [ 14, 8, 1914, 9, 20 ];
LunarMonths[171] = [ 14, 9, 1914, 10, 19 ];
LunarMonths[172] = [ 14, 10, 1914, 11, 18 ];
LunarMonths[173] = [ 14, 11, 1914, 12, 17 ];
LunarMonths[174] = [ 14, 12, 1915, 1, 15 ];
LunarMonths[175] = [ 15, 1, 1915, 2, 14 ];
LunarMonths[176] = [ 15, 2, 1915, 3, 16 ];
LunarMonths[177] = [ 15, 3, 1915, 4, 14 ];
LunarMonths[178] = [ 15, 4, 1915, 5, 14 ];
LunarMonths[179] = [ 15, 5, 1915, 6, 13 ];
LunarMonths[180] = [ 15, 6, 1915, 7, 12 ];
LunarMonths[181] = [ 15, 7, 1915, 8, 11 ];
LunarMonths[182] = [ 15, 8, 1915, 9, 9 ];
LunarMonths[183] = [ 15, 9, 1915, 10, 9 ];
LunarMonths[184] = [ 15, 10, 1915, 11, 7 ];
LunarMonths[185] = [ 15, 11, 1915, 12, 7 ];
LunarMonths[186] = [ 15, 12, 1916, 1, 5 ];
LunarMonths[187] = [ 16, 1, 1916, 2, 4 ];
LunarMonths[188] = [ 16, 2, 1916, 3, 4 ];
LunarMonths[189] = [ 16, 3, 1916, 4, 3 ];
LunarMonths[190] = [ 16, 4, 1916, 5, 2 ];
LunarMonths[191] = [ 16, 5, 1916, 6, 1 ];
LunarMonths[192] = [ 16, 6, 1916, 6, 30 ];
LunarMonths[193] = [ 16, 7, 1916, 7, 30 ];
LunarMonths[194] = [ 16, 8, 1916, 8, 29 ];
LunarMonths[195] = [ 16, 9, 1916, 9, 27 ];
LunarMonths[196] = [ 16, 10, 1916, 10, 27 ];
LunarMonths[197] = [ 16, 11, 1916, 11, 25 ];
LunarMonths[198] = [ 16, 12, 1916, 12, 25 ];
LunarMonths[199] = [ 17, 1, 1917, 1, 23 ];
LunarMonths[200] = [ 17, 2, 1917, 2, 22 ];
LunarMonths[201] = [ 17, 0, 1917, 3, 23 ];
LunarMonths[202] = [ 17, 3, 1917, 4, 21 ];
LunarMonths[203] = [ 17, 4, 1917, 5, 21 ];
LunarMonths[204] = [ 17, 5, 1917, 6, 19 ];
LunarMonths[205] = [ 17, 6, 1917, 7, 19 ];
LunarMonths[206] = [ 17, 7, 1917, 8, 18 ];
LunarMonths[207] = [ 17, 8, 1917, 9, 16 ];
LunarMonths[208] = [ 17, 9, 1917, 10, 16 ];
LunarMonths[209] = [ 17, 10, 1917, 11, 15 ];
LunarMonths[210] = [ 17, 11, 1917, 12, 14 ];
LunarMonths[211] = [ 17, 12, 1918, 1, 13 ];
LunarMonths[212] = [ 18, 1, 1918, 2, 11 ];
LunarMonths[213] = [ 18, 2, 1918, 3, 13 ];
LunarMonths[214] = [ 18, 3, 1918, 4, 11 ];
LunarMonths[215] = [ 18, 4, 1918, 5, 10 ];
LunarMonths[216] = [ 18, 5, 1918, 6, 9 ];
LunarMonths[217] = [ 18, 6, 1918, 7, 8 ];
LunarMonths[218] = [ 18, 7, 1918, 8, 7 ];
LunarMonths[219] = [ 18, 8, 1918, 9, 5 ];
LunarMonths[220] = [ 18, 9, 1918, 10, 5 ];
LunarMonths[221] = [ 18, 10, 1918, 11, 4 ];
LunarMonths[222] = [ 18, 11, 1918, 12, 3 ];
LunarMonths[223] = [ 18, 12, 1919, 1, 2 ];
LunarMonths[224] = [ 19, 1, 1919, 2, 1 ];
LunarMonths[225] = [ 19, 2, 1919, 3, 2 ];
LunarMonths[226] = [ 19, 3, 1919, 4, 1 ];
LunarMonths[227] = [ 19, 4, 1919, 4, 30 ];
LunarMonths[228] = [ 19, 5, 1919, 5, 29 ];
LunarMonths[229] = [ 19, 6, 1919, 6, 28 ];
LunarMonths[230] = [ 19, 7, 1919, 7, 27 ];
LunarMonths[231] = [ 19, 0, 1919, 8, 25 ];
LunarMonths[232] = [ 19, 8, 1919, 9, 24 ];
LunarMonths[233] = [ 19, 9, 1919, 10, 24 ];
LunarMonths[234] = [ 19, 10, 1919, 11, 22 ];
LunarMonths[235] = [ 19, 11, 1919, 12, 22 ];
LunarMonths[236] = [ 19, 12, 1920, 1, 21 ];
LunarMonths[237] = [ 20, 1, 1920, 2, 20 ];
LunarMonths[238] = [ 20, 2, 1920, 3, 20 ];
LunarMonths[239] = [ 20, 3, 1920, 4, 19 ];
LunarMonths[240] = [ 20, 4, 1920, 5, 18 ];
LunarMonths[241] = [ 20, 5, 1920, 6, 16 ];
LunarMonths[242] = [ 20, 6, 1920, 7, 16 ];
LunarMonths[243] = [ 20, 7, 1920, 8, 14 ];
LunarMonths[244] = [ 20, 8, 1920, 9, 12 ];
LunarMonths[245] = [ 20, 9, 1920, 10, 12 ];
LunarMonths[246] = [ 20, 10, 1920, 11, 11 ];
LunarMonths[247] = [ 20, 11, 1920, 12, 10 ];
LunarMonths[248] = [ 20, 12, 1921, 1, 9 ];
LunarMonths[249] = [ 21, 1, 1921, 2, 8 ];
LunarMonths[250] = [ 21, 2, 1921, 3, 10 ];
LunarMonths[251] = [ 21, 3, 1921, 4, 8 ];
LunarMonths[252] = [ 21, 4, 1921, 5, 8 ];
LunarMonths[253] = [ 21, 5, 1921, 6, 6 ];
LunarMonths[254] = [ 21, 6, 1921, 7, 5 ];
LunarMonths[255] = [ 21, 7, 1921, 8, 4 ];
LunarMonths[256] = [ 21, 8, 1921, 9, 2 ];
LunarMonths[257] = [ 21, 9, 1921, 10, 1 ];
LunarMonths[258] = [ 21, 10, 1921, 10, 31 ];
LunarMonths[259] = [ 21, 11, 1921, 11, 29 ];
LunarMonths[260] = [ 21, 12, 1921, 12, 29 ];
LunarMonths[261] = [ 22, 1, 1922, 1, 28 ];
LunarMonths[262] = [ 22, 2, 1922, 2, 27 ];
LunarMonths[263] = [ 22, 3, 1922, 3, 28 ];
LunarMonths[264] = [ 22, 4, 1922, 4, 27 ];
LunarMonths[265] = [ 22, 5, 1922, 5, 27 ];
LunarMonths[266] = [ 22, 0, 1922, 6, 25 ];
LunarMonths[267] = [ 22, 6, 1922, 7, 24 ];
LunarMonths[268] = [ 22, 7, 1922, 8, 23 ];
LunarMonths[269] = [ 22, 8, 1922, 9, 21 ];
LunarMonths[270] = [ 22, 9, 1922, 10, 20 ];
LunarMonths[271] = [ 22, 10, 1922, 11, 19 ];
LunarMonths[272] = [ 22, 11, 1922, 12, 18 ];
LunarMonths[273] = [ 22, 12, 1923, 1, 17 ];
LunarMonths[274] = [ 23, 1, 1923, 2, 16 ];
LunarMonths[275] = [ 23, 2, 1923, 3, 17 ];
LunarMonths[276] = [ 23, 3, 1923, 4, 16 ];
LunarMonths[277] = [ 23, 4, 1923, 5, 16 ];
LunarMonths[278] = [ 23, 5, 1923, 6, 14 ];
LunarMonths[279] = [ 23, 6, 1923, 7, 14 ];
LunarMonths[280] = [ 23, 7, 1923, 8, 12 ];
LunarMonths[281] = [ 23, 8, 1923, 9, 11 ];
LunarMonths[282] = [ 23, 9, 1923, 10, 10 ];
LunarMonths[283] = [ 23, 10, 1923, 11, 8 ];
LunarMonths[284] = [ 23, 11, 1923, 12, 8 ];
LunarMonths[285] = [ 23, 12, 1924, 1, 6 ];
LunarMonths[286] = [ 24, 1, 1924, 2, 5 ];
LunarMonths[287] = [ 24, 2, 1924, 3, 5 ];
LunarMonths[288] = [ 24, 3, 1924, 4, 4 ];
LunarMonths[289] = [ 24, 4, 1924, 5, 4 ];
LunarMonths[290] = [ 24, 5, 1924, 6, 2 ];
LunarMonths[291] = [ 24, 6, 1924, 7, 2 ];
LunarMonths[292] = [ 24, 7, 1924, 8, 1 ];
LunarMonths[293] = [ 24, 8, 1924, 8, 30 ];
LunarMonths[294] = [ 24, 9, 1924, 9, 29 ];
LunarMonths[295] = [ 24, 10, 1924, 10, 28 ];
LunarMonths[296] = [ 24, 11, 1924, 11, 27 ];
LunarMonths[297] = [ 24, 12, 1924, 12, 26 ];
LunarMonths[298] = [ 25, 1, 1925, 1, 24 ];
LunarMonths[299] = [ 25, 2, 1925, 2, 23 ];
LunarMonths[300] = [ 25, 3, 1925, 3, 24 ];
LunarMonths[301] = [ 25, 4, 1925, 4, 23 ];
LunarMonths[302] = [ 25, 0, 1925, 5, 22 ];
LunarMonths[303] = [ 25, 5, 1925, 6, 21 ];
LunarMonths[304] = [ 25, 6, 1925, 7, 21 ];
LunarMonths[305] = [ 25, 7, 1925, 8, 19 ];
LunarMonths[306] = [ 25, 8, 1925, 9, 18 ];
LunarMonths[307] = [ 25, 9, 1925, 10, 18 ];
LunarMonths[308] = [ 25, 10, 1925, 11, 16 ];
LunarMonths[309] = [ 25, 11, 1925, 12, 16 ];
LunarMonths[310] = [ 25, 12, 1926, 1, 14 ];
LunarMonths[311] = [ 26, 1, 1926, 2, 13 ];
LunarMonths[312] = [ 26, 2, 1926, 3, 14 ];
LunarMonths[313] = [ 26, 3, 1926, 4, 12 ];
LunarMonths[314] = [ 26, 4, 1926, 5, 12 ];
LunarMonths[315] = [ 26, 5, 1926, 6, 10 ];
LunarMonths[316] = [ 26, 6, 1926, 7, 10 ];
LunarMonths[317] = [ 26, 7, 1926, 8, 8 ];
LunarMonths[318] = [ 26, 8, 1926, 9, 7 ];
LunarMonths[319] = [ 26, 9, 1926, 10, 7 ];
LunarMonths[320] = [ 26, 10, 1926, 11, 5 ];
LunarMonths[321] = [ 26, 11, 1926, 12, 5 ];
LunarMonths[322] = [ 26, 12, 1927, 1, 4 ];
LunarMonths[323] = [ 27, 1, 1927, 2, 2 ];
LunarMonths[324] = [ 27, 2, 1927, 3, 4 ];
LunarMonths[325] = [ 27, 3, 1927, 4, 2 ];
LunarMonths[326] = [ 27, 4, 1927, 5, 1 ];
LunarMonths[327] = [ 27, 5, 1927, 5, 31 ];
LunarMonths[328] = [ 27, 6, 1927, 6, 29 ];
LunarMonths[329] = [ 27, 7, 1927, 7, 29 ];
LunarMonths[330] = [ 27, 8, 1927, 8, 27 ];
LunarMonths[331] = [ 27, 9, 1927, 9, 26 ];
LunarMonths[332] = [ 27, 10, 1927, 10, 25 ];
LunarMonths[333] = [ 27, 11, 1927, 11, 24 ];
LunarMonths[334] = [ 27, 12, 1927, 12, 24 ];
LunarMonths[335] = [ 28, 1, 1928, 1, 23 ];
LunarMonths[336] = [ 28, 2, 1928, 2, 21 ];
LunarMonths[337] = [ 28, 0, 1928, 3, 22 ];
LunarMonths[338] = [ 28, 3, 1928, 4, 20 ];
LunarMonths[339] = [ 28, 4, 1928, 5, 19 ];
LunarMonths[340] = [ 28, 5, 1928, 6, 18 ];
LunarMonths[341] = [ 28, 6, 1928, 7, 17 ];
LunarMonths[342] = [ 28, 7, 1928, 8, 15 ];
LunarMonths[343] = [ 28, 8, 1928, 9, 14 ];
LunarMonths[344] = [ 28, 9, 1928, 10, 13 ];
LunarMonths[345] = [ 28, 10, 1928, 11, 12 ];
LunarMonths[346] = [ 28, 11, 1928, 12, 12 ];
LunarMonths[347] = [ 28, 12, 1929, 1, 11 ];
LunarMonths[348] = [ 29, 1, 1929, 2, 10 ];
LunarMonths[349] = [ 29, 2, 1929, 3, 11 ];
LunarMonths[350] = [ 29, 3, 1929, 4, 10 ];
LunarMonths[351] = [ 29, 4, 1929, 5, 9 ];
LunarMonths[352] = [ 29, 5, 1929, 6, 7 ];
LunarMonths[353] = [ 29, 6, 1929, 7, 7 ];
LunarMonths[354] = [ 29, 7, 1929, 8, 5 ];
LunarMonths[355] = [ 29, 8, 1929, 9, 3 ];
LunarMonths[356] = [ 29, 9, 1929, 10, 3 ];
LunarMonths[357] = [ 29, 10, 1929, 11, 1 ];
LunarMonths[358] = [ 29, 11, 1929, 12, 1 ];
LunarMonths[359] = [ 29, 12, 1929, 12, 31 ];
LunarMonths[360] = [ 30, 1, 1930, 1, 30 ];
LunarMonths[361] = [ 30, 2, 1930, 2, 28 ];
LunarMonths[362] = [ 30, 3, 1930, 3, 30 ];
LunarMonths[363] = [ 30, 4, 1930, 4, 29 ];
LunarMonths[364] = [ 30, 5, 1930, 5, 28 ];
LunarMonths[365] = [ 30, 6, 1930, 6, 26 ];
LunarMonths[366] = [ 30, 0, 1930, 7, 26 ];
LunarMonths[367] = [ 30, 7, 1930, 8, 24 ];
LunarMonths[368] = [ 30, 8, 1930, 9, 22 ];
LunarMonths[369] = [ 30, 9, 1930, 10, 22 ];
LunarMonths[370] = [ 30, 10, 1930, 11, 20 ];
LunarMonths[371] = [ 30, 11, 1930, 12, 20 ];
LunarMonths[372] = [ 30, 12, 1931, 1, 19 ];
LunarMonths[373] = [ 31, 1, 1931, 2, 17 ];
LunarMonths[374] = [ 31, 2, 1931, 3, 19 ];
LunarMonths[375] = [ 31, 3, 1931, 4, 18 ];
LunarMonths[376] = [ 31, 4, 1931, 5, 17 ];
LunarMonths[377] = [ 31, 5, 1931, 6, 16 ];
LunarMonths[378] = [ 31, 6, 1931, 7, 15 ];
LunarMonths[379] = [ 31, 7, 1931, 8, 14 ];
LunarMonths[380] = [ 31, 8, 1931, 9, 12 ];
LunarMonths[381] = [ 31, 9, 1931, 10, 11 ];
LunarMonths[382] = [ 31, 10, 1931, 11, 10 ];
LunarMonths[383] = [ 31, 11, 1931, 12, 9 ];
LunarMonths[384] = [ 31, 12, 1932, 1, 8 ];
LunarMonths[385] = [ 32, 1, 1932, 2, 6 ];
LunarMonths[386] = [ 32, 2, 1932, 3, 7 ];
LunarMonths[387] = [ 32, 3, 1932, 4, 6 ];
LunarMonths[388] = [ 32, 4, 1932, 5, 6 ];
LunarMonths[389] = [ 32, 5, 1932, 6, 4 ];
LunarMonths[390] = [ 32, 6, 1932, 7, 4 ];
LunarMonths[391] = [ 32, 7, 1932, 8, 2 ];
LunarMonths[392] = [ 32, 8, 1932, 9, 1 ];
LunarMonths[393] = [ 32, 9, 1932, 9, 30 ];
LunarMonths[394] = [ 32, 10, 1932, 10, 29 ];
LunarMonths[395] = [ 32, 11, 1932, 11, 28 ];
LunarMonths[396] = [ 32, 12, 1932, 12, 27 ];
LunarMonths[397] = [ 33, 1, 1933, 1, 26 ];
LunarMonths[398] = [ 33, 2, 1933, 2, 24 ];
LunarMonths[399] = [ 33, 3, 1933, 3, 26 ];
LunarMonths[400] = [ 33, 4, 1933, 4, 25 ];
LunarMonths[401] = [ 33, 5, 1933, 5, 24 ];
LunarMonths[402] = [ 33, 0, 1933, 6, 23 ];
LunarMonths[403] = [ 33, 6, 1933, 7, 23 ];
LunarMonths[404] = [ 33, 7, 1933, 8, 21 ];
LunarMonths[405] = [ 33, 8, 1933, 9, 20 ];
LunarMonths[406] = [ 33, 9, 1933, 10, 19 ];
LunarMonths[407] = [ 33, 10, 1933, 11, 18 ];
LunarMonths[408] = [ 33, 11, 1933, 12, 17 ];
LunarMonths[409] = [ 33, 12, 1934, 1, 15 ];
LunarMonths[410] = [ 34, 1, 1934, 2, 14 ];
LunarMonths[411] = [ 34, 2, 1934, 3, 15 ];
LunarMonths[412] = [ 34, 3, 1934, 4, 14 ];
LunarMonths[413] = [ 34, 4, 1934, 5, 13 ];
LunarMonths[414] = [ 34, 5, 1934, 6, 12 ];
LunarMonths[415] = [ 34, 6, 1934, 7, 12 ];
LunarMonths[416] = [ 34, 7, 1934, 8, 10 ];
LunarMonths[417] = [ 34, 8, 1934, 9, 9 ];
LunarMonths[418] = [ 34, 9, 1934, 10, 8 ];
LunarMonths[419] = [ 34, 10, 1934, 11, 7 ];
LunarMonths[420] = [ 34, 11, 1934, 12, 7 ];
LunarMonths[421] = [ 34, 12, 1935, 1, 5 ];
LunarMonths[422] = [ 35, 1, 1935, 2, 4 ];
LunarMonths[423] = [ 35, 2, 1935, 3, 5 ];
LunarMonths[424] = [ 35, 3, 1935, 4, 3 ];
LunarMonths[425] = [ 35, 4, 1935, 5, 3 ];
LunarMonths[426] = [ 35, 5, 1935, 6, 1 ];
LunarMonths[427] = [ 35, 6, 1935, 7, 1 ];
LunarMonths[428] = [ 35, 7, 1935, 7, 30 ];
LunarMonths[429] = [ 35, 8, 1935, 8, 29 ];
LunarMonths[430] = [ 35, 9, 1935, 9, 28 ];
LunarMonths[431] = [ 35, 10, 1935, 10, 27 ];
LunarMonths[432] = [ 35, 11, 1935, 11, 26 ];
LunarMonths[433] = [ 35, 12, 1935, 12, 26 ];
LunarMonths[434] = [ 36, 1, 1936, 1, 24 ];
LunarMonths[435] = [ 36, 2, 1936, 2, 23 ];
LunarMonths[436] = [ 36, 3, 1936, 3, 23 ];
LunarMonths[437] = [ 36, 0, 1936, 4, 21 ];
LunarMonths[438] = [ 36, 4, 1936, 5, 21 ];
LunarMonths[439] = [ 36, 5, 1936, 6, 19 ];
LunarMonths[440] = [ 36, 6, 1936, 7, 18 ];
LunarMonths[441] = [ 36, 7, 1936, 8, 17 ];
LunarMonths[442] = [ 36, 8, 1936, 9, 16 ];
LunarMonths[443] = [ 36, 9, 1936, 10, 15 ];
LunarMonths[444] = [ 36, 10, 1936, 11, 14 ];
LunarMonths[445] = [ 36, 11, 1936, 12, 14 ];
LunarMonths[446] = [ 36, 12, 1937, 1, 13 ];
LunarMonths[447] = [ 37, 1, 1937, 2, 11 ];
LunarMonths[448] = [ 37, 2, 1937, 3, 13 ];
LunarMonths[449] = [ 37, 3, 1937, 4, 11 ];
LunarMonths[450] = [ 37, 4, 1937, 5, 10 ];
LunarMonths[451] = [ 37, 5, 1937, 6, 9 ];
LunarMonths[452] = [ 37, 6, 1937, 7, 8 ];
LunarMonths[453] = [ 37, 7, 1937, 8, 6 ];
LunarMonths[454] = [ 37, 8, 1937, 9, 5 ];
LunarMonths[455] = [ 37, 9, 1937, 10, 4 ];
LunarMonths[456] = [ 37, 10, 1937, 11, 3 ];
LunarMonths[457] = [ 37, 11, 1937, 12, 3 ];
LunarMonths[458] = [ 37, 12, 1938, 1, 2 ];
LunarMonths[459] = [ 38, 1, 1938, 1, 31 ];
LunarMonths[460] = [ 38, 2, 1938, 3, 2 ];
LunarMonths[461] = [ 38, 3, 1938, 4, 1 ];
LunarMonths[462] = [ 38, 4, 1938, 4, 30 ];
LunarMonths[463] = [ 38, 5, 1938, 5, 29 ];
LunarMonths[464] = [ 38, 6, 1938, 6, 28 ];
LunarMonths[465] = [ 38, 7, 1938, 7, 27 ];
LunarMonths[466] = [ 38, 0, 1938, 8, 25 ];
LunarMonths[467] = [ 38, 8, 1938, 9, 24 ];
LunarMonths[468] = [ 38, 9, 1938, 10, 23 ];
LunarMonths[469] = [ 38, 10, 1938, 11, 22 ];
LunarMonths[470] = [ 38, 11, 1938, 12, 22 ];
LunarMonths[471] = [ 38, 12, 1939, 1, 20 ];
LunarMonths[472] = [ 39, 1, 1939, 2, 19 ];
LunarMonths[473] = [ 39, 2, 1939, 3, 21 ];
LunarMonths[474] = [ 39, 3, 1939, 4, 20 ];
LunarMonths[475] = [ 39, 4, 1939, 5, 19 ];
LunarMonths[476] = [ 39, 5, 1939, 6, 17 ];
LunarMonths[477] = [ 39, 6, 1939, 7, 17 ];
LunarMonths[478] = [ 39, 7, 1939, 8, 15 ];
LunarMonths[479] = [ 39, 8, 1939, 9, 13 ];
LunarMonths[480] = [ 39, 9, 1939, 10, 13 ];
LunarMonths[481] = [ 39, 10, 1939, 11, 11 ];
LunarMonths[482] = [ 39, 11, 1939, 12, 11 ];
LunarMonths[483] = [ 39, 12, 1940, 1, 9 ];
LunarMonths[484] = [ 40, 1, 1940, 2, 8 ];
LunarMonths[485] = [ 40, 2, 1940, 3, 9 ];
LunarMonths[486] = [ 40, 3, 1940, 4, 8 ];
LunarMonths[487] = [ 40, 4, 1940, 5, 7 ];
LunarMonths[488] = [ 40, 5, 1940, 6, 6 ];
LunarMonths[489] = [ 40, 6, 1940, 7, 5 ];
LunarMonths[490] = [ 40, 7, 1940, 8, 4 ];
LunarMonths[491] = [ 40, 8, 1940, 9, 2 ];
LunarMonths[492] = [ 40, 9, 1940, 10, 1 ];
LunarMonths[493] = [ 40, 10, 1940, 10, 31 ];
LunarMonths[494] = [ 40, 11, 1940, 11, 29 ];
LunarMonths[495] = [ 40, 12, 1940, 12, 29 ];
LunarMonths[496] = [ 41, 1, 1941, 1, 27 ];
LunarMonths[497] = [ 41, 2, 1941, 2, 26 ];
LunarMonths[498] = [ 41, 3, 1941, 3, 28 ];
LunarMonths[499] = [ 41, 4, 1941, 4, 26 ];
LunarMonths[500] = [ 41, 5, 1941, 5, 26 ];
LunarMonths[501] = [ 41, 6, 1941, 6, 25 ];
LunarMonths[502] = [ 41, 0, 1941, 7, 24 ];
LunarMonths[503] = [ 41, 7, 1941, 8, 23 ];
LunarMonths[504] = [ 41, 8, 1941, 9, 21 ];
LunarMonths[505] = [ 41, 9, 1941, 10, 20 ];
LunarMonths[506] = [ 41, 10, 1941, 11, 19 ];
LunarMonths[507] = [ 41, 11, 1941, 12, 18 ];
LunarMonths[508] = [ 41, 12, 1942, 1, 17 ];
LunarMonths[509] = [ 42, 1, 1942, 2, 15 ];
LunarMonths[510] = [ 42, 2, 1942, 3, 17 ];
LunarMonths[511] = [ 42, 3, 1942, 4, 15 ];
LunarMonths[512] = [ 42, 4, 1942, 5, 15 ];
LunarMonths[513] = [ 42, 5, 1942, 6, 14 ];
LunarMonths[514] = [ 42, 6, 1942, 7, 13 ];
LunarMonths[515] = [ 42, 7, 1942, 8, 12 ];
LunarMonths[516] = [ 42, 8, 1942, 9, 10 ];
LunarMonths[517] = [ 42, 9, 1942, 10, 10 ];
LunarMonths[518] = [ 42, 10, 1942, 11, 8 ];
LunarMonths[519] = [ 42, 11, 1942, 12, 8 ];
LunarMonths[520] = [ 42, 12, 1943, 1, 6 ];
LunarMonths[521] = [ 43, 1, 1943, 2, 5 ];
LunarMonths[522] = [ 43, 2, 1943, 3, 6 ];
LunarMonths[523] = [ 43, 3, 1943, 4, 5 ];
LunarMonths[524] = [ 43, 4, 1943, 5, 4 ];
LunarMonths[525] = [ 43, 5, 1943, 6, 3 ];
LunarMonths[526] = [ 43, 6, 1943, 7, 2 ];
LunarMonths[527] = [ 43, 7, 1943, 8, 1 ];
LunarMonths[528] = [ 43, 8, 1943, 8, 31 ];
LunarMonths[529] = [ 43, 9, 1943, 9, 29 ];
LunarMonths[530] = [ 43, 10, 1943, 10, 29 ];
LunarMonths[531] = [ 43, 11, 1943, 11, 27 ];
LunarMonths[532] = [ 43, 12, 1943, 12, 27 ];
LunarMonths[533] = [ 44, 1, 1944, 1, 25 ];
LunarMonths[534] = [ 44, 2, 1944, 2, 24 ];
LunarMonths[535] = [ 44, 3, 1944, 3, 24 ];
LunarMonths[536] = [ 44, 4, 1944, 4, 23 ];
LunarMonths[537] = [ 44, 0, 1944, 5, 22 ];
LunarMonths[538] = [ 44, 5, 1944, 6, 21 ];
LunarMonths[539] = [ 44, 6, 1944, 7, 20 ];
LunarMonths[540] = [ 44, 7, 1944, 8, 19 ];
LunarMonths[541] = [ 44, 8, 1944, 9, 17 ];
LunarMonths[542] = [ 44, 9, 1944, 10, 17 ];
LunarMonths[543] = [ 44, 10, 1944, 11, 16 ];
LunarMonths[544] = [ 44, 11, 1944, 12, 15 ];
LunarMonths[545] = [ 44, 12, 1945, 1, 14 ];
LunarMonths[546] = [ 45, 1, 1945, 2, 13 ];
LunarMonths[547] = [ 45, 2, 1945, 3, 14 ];
LunarMonths[548] = [ 45, 3, 1945, 4, 12 ];
LunarMonths[549] = [ 45, 4, 1945, 5, 12 ];
LunarMonths[550] = [ 45, 5, 1945, 6, 10 ];
LunarMonths[551] = [ 45, 6, 1945, 7, 9 ];
LunarMonths[552] = [ 45, 7, 1945, 8, 8 ];
LunarMonths[553] = [ 45, 8, 1945, 9, 6 ];
LunarMonths[554] = [ 45, 9, 1945, 10, 6 ];
LunarMonths[555] = [ 45, 10, 1945, 11, 5 ];
LunarMonths[556] = [ 45, 11, 1945, 12, 5 ];
LunarMonths[557] = [ 45, 12, 1946, 1, 3 ];
LunarMonths[558] = [ 46, 1, 1946, 2, 2 ];
LunarMonths[559] = [ 46, 2, 1946, 3, 4 ];
LunarMonths[560] = [ 46, 3, 1946, 4, 2 ];
LunarMonths[561] = [ 46, 4, 1946, 5, 1 ];
LunarMonths[562] = [ 46, 5, 1946, 5, 31 ];
LunarMonths[563] = [ 46, 6, 1946, 6, 29 ];
LunarMonths[564] = [ 46, 7, 1946, 7, 28 ];
LunarMonths[565] = [ 46, 8, 1946, 8, 27 ];
LunarMonths[566] = [ 46, 9, 1946, 9, 25 ];
LunarMonths[567] = [ 46, 10, 1946, 10, 25 ];
LunarMonths[568] = [ 46, 11, 1946, 11, 24 ];
LunarMonths[569] = [ 46, 12, 1946, 12, 23 ];
LunarMonths[570] = [ 47, 1, 1947, 1, 22 ];
LunarMonths[571] = [ 47, 2, 1947, 2, 21 ];
LunarMonths[572] = [ 47, 0, 1947, 3, 23 ];
LunarMonths[573] = [ 47, 3, 1947, 4, 21 ];
LunarMonths[574] = [ 47, 4, 1947, 5, 20 ];
LunarMonths[575] = [ 47, 5, 1947, 6, 19 ];
LunarMonths[576] = [ 47, 6, 1947, 7, 18 ];
LunarMonths[577] = [ 47, 7, 1947, 8, 16 ];
LunarMonths[578] = [ 47, 8, 1947, 9, 15 ];
LunarMonths[579] = [ 47, 9, 1947, 10, 14 ];
LunarMonths[580] = [ 47, 10, 1947, 11, 13 ];
LunarMonths[581] = [ 47, 11, 1947, 12, 12 ];
LunarMonths[582] = [ 47, 12, 1948, 1, 11 ];
LunarMonths[583] = [ 48, 1, 1948, 2, 10 ];
LunarMonths[584] = [ 48, 2, 1948, 3, 11 ];
LunarMonths[585] = [ 48, 3, 1948, 4, 9 ];
LunarMonths[586] = [ 48, 4, 1948, 5, 9 ];
LunarMonths[587] = [ 48, 5, 1948, 6, 7 ];
LunarMonths[588] = [ 48, 6, 1948, 7, 7 ];
LunarMonths[589] = [ 48, 7, 1948, 8, 5 ];
LunarMonths[590] = [ 48, 8, 1948, 9, 3 ];
LunarMonths[591] = [ 48, 9, 1948, 10, 3 ];
LunarMonths[592] = [ 48, 10, 1948, 11, 1 ];
LunarMonths[593] = [ 48, 11, 1948, 12, 1 ];
LunarMonths[594] = [ 48, 12, 1948, 12, 30 ];
LunarMonths[595] = [ 49, 1, 1949, 1, 29 ];
LunarMonths[596] = [ 49, 2, 1949, 2, 28 ];
LunarMonths[597] = [ 49, 3, 1949, 3, 29 ];
LunarMonths[598] = [ 49, 4, 1949, 4, 28 ];
LunarMonths[599] = [ 49, 5, 1949, 5, 28 ];
LunarMonths[600] = [ 49, 6, 1949, 6, 26 ];
LunarMonths[601] = [ 49, 7, 1949, 7, 26 ];
LunarMonths[602] = [ 49, 0, 1949, 8, 24 ];
LunarMonths[603] = [ 49, 8, 1949, 9, 22 ];
LunarMonths[604] = [ 49, 9, 1949, 10, 22 ];
LunarMonths[605] = [ 49, 10, 1949, 11, 20 ];
LunarMonths[606] = [ 49, 11, 1949, 12, 20 ];
LunarMonths[607] = [ 49, 12, 1950, 1, 18 ];
LunarMonths[608] = [ 50, 1, 1950, 2, 17 ];
LunarMonths[609] = [ 50, 2, 1950, 3, 18 ];
LunarMonths[610] = [ 50, 3, 1950, 4, 17 ];
LunarMonths[611] = [ 50, 4, 1950, 5, 17 ];
LunarMonths[612] = [ 50, 5, 1950, 6, 15 ];
LunarMonths[613] = [ 50, 6, 1950, 7, 15 ];
LunarMonths[614] = [ 50, 7, 1950, 8, 14 ];
LunarMonths[615] = [ 50, 8, 1950, 9, 12 ];
LunarMonths[616] = [ 50, 9, 1950, 10, 11 ];
LunarMonths[617] = [ 50, 10, 1950, 11, 10 ];
LunarMonths[618] = [ 50, 11, 1950, 12, 9 ];
LunarMonths[619] = [ 50, 12, 1951, 1, 8 ];
LunarMonths[620] = [ 51, 1, 1951, 2, 6 ];
LunarMonths[621] = [ 51, 2, 1951, 3, 8 ];
LunarMonths[622] = [ 51, 3, 1951, 4, 6 ];
LunarMonths[623] = [ 51, 4, 1951, 5, 6 ];
LunarMonths[624] = [ 51, 5, 1951, 6, 5 ];
LunarMonths[625] = [ 51, 6, 1951, 7, 4 ];
LunarMonths[626] = [ 51, 7, 1951, 8, 3 ];
LunarMonths[627] = [ 51, 8, 1951, 9, 1 ];
LunarMonths[628] = [ 51, 9, 1951, 10, 1 ];
LunarMonths[629] = [ 51, 10, 1951, 10, 30 ];
LunarMonths[630] = [ 51, 11, 1951, 11, 29 ];
LunarMonths[631] = [ 51, 12, 1951, 12, 28 ];
LunarMonths[632] = [ 52, 1, 1952, 1, 27 ];
LunarMonths[633] = [ 52, 2, 1952, 2, 25 ];
LunarMonths[634] = [ 52, 3, 1952, 3, 26 ];
LunarMonths[635] = [ 52, 4, 1952, 4, 24 ];
LunarMonths[636] = [ 52, 5, 1952, 5, 24 ];
LunarMonths[637] = [ 52, 0, 1952, 6, 22 ];
LunarMonths[638] = [ 52, 6, 1952, 7, 22 ];
LunarMonths[639] = [ 52, 7, 1952, 8, 20 ];
LunarMonths[640] = [ 52, 8, 1952, 9, 19 ];
LunarMonths[641] = [ 52, 9, 1952, 10, 19 ];
LunarMonths[642] = [ 52, 10, 1952, 11, 17 ];
LunarMonths[643] = [ 52, 11, 1952, 12, 17 ];
LunarMonths[644] = [ 52, 12, 1953, 1, 15 ];
LunarMonths[645] = [ 53, 1, 1953, 2, 14 ];
LunarMonths[646] = [ 53, 2, 1953, 3, 15 ];
LunarMonths[647] = [ 53, 3, 1953, 4, 14 ];
LunarMonths[648] = [ 53, 4, 1953, 5, 13 ];
LunarMonths[649] = [ 53, 5, 1953, 6, 11 ];
LunarMonths[650] = [ 53, 6, 1953, 7, 11 ];
LunarMonths[651] = [ 53, 7, 1953, 8, 10 ];
LunarMonths[652] = [ 53, 8, 1953, 9, 8 ];
LunarMonths[653] = [ 53, 9, 1953, 10, 8 ];
LunarMonths[654] = [ 53, 10, 1953, 11, 7 ];
LunarMonths[655] = [ 53, 11, 1953, 12, 6 ];
LunarMonths[656] = [ 53, 12, 1954, 1, 5 ];
LunarMonths[657] = [ 54, 1, 1954, 2, 3 ];
LunarMonths[658] = [ 54, 2, 1954, 3, 5 ];
LunarMonths[659] = [ 54, 3, 1954, 4, 3 ];
LunarMonths[660] = [ 54, 4, 1954, 5, 3 ];
LunarMonths[661] = [ 54, 5, 1954, 6, 1 ];
LunarMonths[662] = [ 54, 6, 1954, 6, 30 ];
LunarMonths[663] = [ 54, 7, 1954, 7, 30 ];
LunarMonths[664] = [ 54, 8, 1954, 8, 28 ];
LunarMonths[665] = [ 54, 9, 1954, 9, 27 ];
LunarMonths[666] = [ 54, 10, 1954, 10, 27 ];
LunarMonths[667] = [ 54, 11, 1954, 11, 25 ];
LunarMonths[668] = [ 54, 12, 1954, 12, 25 ];
LunarMonths[669] = [ 55, 1, 1955, 1, 24 ];
LunarMonths[670] = [ 55, 2, 1955, 2, 22 ];
LunarMonths[671] = [ 55, 3, 1955, 3, 24 ];
LunarMonths[672] = [ 55, 0, 1955, 4, 22 ];
LunarMonths[673] = [ 55, 4, 1955, 5, 22 ];
LunarMonths[674] = [ 55, 5, 1955, 6, 20 ];
LunarMonths[675] = [ 55, 6, 1955, 7, 19 ];
LunarMonths[676] = [ 55, 7, 1955, 8, 18 ];
LunarMonths[677] = [ 55, 8, 1955, 9, 16 ];
LunarMonths[678] = [ 55, 9, 1955, 10, 16 ];
LunarMonths[679] = [ 55, 10, 1955, 11, 14 ];
LunarMonths[680] = [ 55, 11, 1955, 12, 14 ];
LunarMonths[681] = [ 55, 12, 1956, 1, 13 ];
LunarMonths[682] = [ 56, 1, 1956, 2, 12 ];
LunarMonths[683] = [ 56, 2, 1956, 3, 12 ];
LunarMonths[684] = [ 56, 3, 1956, 4, 11 ];
LunarMonths[685] = [ 56, 4, 1956, 5, 10 ];
LunarMonths[686] = [ 56, 5, 1956, 6, 9 ];
LunarMonths[687] = [ 56, 6, 1956, 7, 8 ];
LunarMonths[688] = [ 56, 7, 1956, 8, 6 ];
LunarMonths[689] = [ 56, 8, 1956, 9, 5 ];
LunarMonths[690] = [ 56, 9, 1956, 10, 4 ];
LunarMonths[691] = [ 56, 10, 1956, 11, 3 ];
LunarMonths[692] = [ 56, 11, 1956, 12, 2 ];
LunarMonths[693] = [ 56, 12, 1957, 1, 1 ];
LunarMonths[694] = [ 57, 1, 1957, 1, 31 ];
LunarMonths[695] = [ 57, 2, 1957, 3, 2 ];
LunarMonths[696] = [ 57, 3, 1957, 3, 31 ];
LunarMonths[697] = [ 57, 4, 1957, 4, 30 ];
LunarMonths[698] = [ 57, 5, 1957, 5, 29 ];
LunarMonths[699] = [ 57, 6, 1957, 6, 28 ];
LunarMonths[700] = [ 57, 7, 1957, 7, 27 ];
LunarMonths[701] = [ 57, 8, 1957, 8, 25 ];
LunarMonths[702] = [ 57, 0, 1957, 9, 24 ];
LunarMonths[703] = [ 57, 9, 1957, 10, 23 ];
LunarMonths[704] = [ 57, 10, 1957, 11, 22 ];
LunarMonths[705] = [ 57, 11, 1957, 12, 21 ];
LunarMonths[706] = [ 57, 12, 1958, 1, 20 ];
LunarMonths[707] = [ 58, 1, 1958, 2, 18 ];
LunarMonths[708] = [ 58, 2, 1958, 3, 20 ];
LunarMonths[709] = [ 58, 3, 1958, 4, 19 ];
LunarMonths[710] = [ 58, 4, 1958, 5, 19 ];
LunarMonths[711] = [ 58, 5, 1958, 6, 17 ];
LunarMonths[712] = [ 58, 6, 1958, 7, 17 ];
LunarMonths[713] = [ 58, 7, 1958, 8, 15 ];
LunarMonths[714] = [ 58, 8, 1958, 9, 13 ];
LunarMonths[715] = [ 58, 9, 1958, 10, 13 ];
LunarMonths[716] = [ 58, 10, 1958, 11, 11 ];
LunarMonths[717] = [ 58, 11, 1958, 12, 11 ];
LunarMonths[718] = [ 58, 12, 1959, 1, 9 ];
LunarMonths[719] = [ 59, 1, 1959, 2, 8 ];
LunarMonths[720] = [ 59, 2, 1959, 3, 9 ];
LunarMonths[721] = [ 59, 3, 1959, 4, 8 ];
LunarMonths[722] = [ 59, 4, 1959, 5, 8 ];
LunarMonths[723] = [ 59, 5, 1959, 6, 6 ];
LunarMonths[724] = [ 59, 6, 1959, 7, 6 ];
LunarMonths[725] = [ 59, 7, 1959, 8, 4 ];
LunarMonths[726] = [ 59, 8, 1959, 9, 3 ];
LunarMonths[727] = [ 59, 9, 1959, 10, 2 ];
LunarMonths[728] = [ 59, 10, 1959, 11, 1 ];
LunarMonths[729] = [ 59, 11, 1959, 11, 30 ];
LunarMonths[730] = [ 59, 12, 1959, 12, 30 ];
LunarMonths[731] = [ 60, 1, 1960, 1, 28 ];
LunarMonths[732] = [ 60, 2, 1960, 2, 27 ];
LunarMonths[733] = [ 60, 3, 1960, 3, 27 ];
LunarMonths[734] = [ 60, 4, 1960, 4, 26 ];
LunarMonths[735] = [ 60, 5, 1960, 5, 25 ];
LunarMonths[736] = [ 60, 6, 1960, 6, 24 ];
LunarMonths[737] = [ 60, 0, 1960, 7, 24 ];
LunarMonths[738] = [ 60, 7, 1960, 8, 22 ];
LunarMonths[739] = [ 60, 8, 1960, 9, 21 ];
LunarMonths[740] = [ 60, 9, 1960, 10, 20 ];
LunarMonths[741] = [ 60, 10, 1960, 11, 19 ];
LunarMonths[742] = [ 60, 11, 1960, 12, 18 ];
LunarMonths[743] = [ 60, 12, 1961, 1, 17 ];
LunarMonths[744] = [ 61, 1, 1961, 2, 15 ];
LunarMonths[745] = [ 61, 2, 1961, 3, 17 ];
LunarMonths[746] = [ 61, 3, 1961, 4, 15 ];
LunarMonths[747] = [ 61, 4, 1961, 5, 15 ];
LunarMonths[748] = [ 61, 5, 1961, 6, 13 ];
LunarMonths[749] = [ 61, 6, 1961, 7, 13 ];
LunarMonths[750] = [ 61, 7, 1961, 8, 11 ];
LunarMonths[751] = [ 61, 8, 1961, 9, 10 ];
LunarMonths[752] = [ 61, 9, 1961, 10, 10 ];
LunarMonths[753] = [ 61, 10, 1961, 11, 8 ];
LunarMonths[754] = [ 61, 11, 1961, 12, 8 ];
LunarMonths[755] = [ 61, 12, 1962, 1, 6 ];
LunarMonths[756] = [ 62, 1, 1962, 2, 5 ];
LunarMonths[757] = [ 62, 2, 1962, 3, 6 ];
LunarMonths[758] = [ 62, 3, 1962, 4, 5 ];
LunarMonths[759] = [ 62, 4, 1962, 5, 4 ];
LunarMonths[760] = [ 62, 5, 1962, 6, 2 ];
LunarMonths[761] = [ 62, 6, 1962, 7, 2 ];
LunarMonths[762] = [ 62, 7, 1962, 7, 31 ];
LunarMonths[763] = [ 62, 8, 1962, 8, 30 ];
LunarMonths[764] = [ 62, 9, 1962, 9, 29 ];
LunarMonths[765] = [ 62, 10, 1962, 10, 28 ];
LunarMonths[766] = [ 62, 11, 1962, 11, 27 ];
LunarMonths[767] = [ 62, 12, 1962, 12, 27 ];
LunarMonths[768] = [ 63, 1, 1963, 1, 25 ];
LunarMonths[769] = [ 63, 2, 1963, 2, 24 ];
LunarMonths[770] = [ 63, 3, 1963, 3, 25 ];
LunarMonths[771] = [ 63, 4, 1963, 4, 24 ];
LunarMonths[772] = [ 63, 0, 1963, 5, 23 ];
LunarMonths[773] = [ 63, 5, 1963, 6, 21 ];
LunarMonths[774] = [ 63, 6, 1963, 7, 21 ];
LunarMonths[775] = [ 63, 7, 1963, 8, 19 ];
LunarMonths[776] = [ 63, 8, 1963, 9, 18 ];
LunarMonths[777] = [ 63, 9, 1963, 10, 17 ];
LunarMonths[778] = [ 63, 10, 1963, 11, 16 ];
LunarMonths[779] = [ 63, 11, 1963, 12, 16 ];
LunarMonths[780] = [ 63, 12, 1964, 1, 15 ];
LunarMonths[781] = [ 64, 1, 1964, 2, 13 ];
LunarMonths[782] = [ 64, 2, 1964, 3, 14 ];
LunarMonths[783] = [ 64, 3, 1964, 4, 12 ];
LunarMonths[784] = [ 64, 4, 1964, 5, 12 ];
LunarMonths[785] = [ 64, 5, 1964, 6, 10 ];
LunarMonths[786] = [ 64, 6, 1964, 7, 9 ];
LunarMonths[787] = [ 64, 7, 1964, 8, 8 ];
LunarMonths[788] = [ 64, 8, 1964, 9, 6 ];
LunarMonths[789] = [ 64, 9, 1964, 10, 6 ];
LunarMonths[790] = [ 64, 10, 1964, 11, 4 ];
LunarMonths[791] = [ 64, 11, 1964, 12, 4 ];
LunarMonths[792] = [ 64, 12, 1965, 1, 3 ];
LunarMonths[793] = [ 65, 1, 1965, 2, 2 ];
LunarMonths[794] = [ 65, 2, 1965, 3, 3 ];
LunarMonths[795] = [ 65, 3, 1965, 4, 2 ];
LunarMonths[796] = [ 65, 4, 1965, 5, 1 ];
LunarMonths[797] = [ 65, 5, 1965, 5, 31 ];
LunarMonths[798] = [ 65, 6, 1965, 6, 29 ];
LunarMonths[799] = [ 65, 7, 1965, 7, 28 ];
LunarMonths[800] = [ 65, 8, 1965, 8, 27 ];
LunarMonths[801] = [ 65, 9, 1965, 9, 25 ];
LunarMonths[802] = [ 65, 10, 1965, 10, 24 ];
LunarMonths[803] = [ 65, 11, 1965, 11, 23 ];
LunarMonths[804] = [ 65, 12, 1965, 12, 23 ];
LunarMonths[805] = [ 66, 1, 1966, 1, 21 ];
LunarMonths[806] = [ 66, 2, 1966, 2, 20 ];
LunarMonths[807] = [ 66, 3, 1966, 3, 22 ];
LunarMonths[808] = [ 66, 0, 1966, 4, 21 ];
LunarMonths[809] = [ 66, 4, 1966, 5, 20 ];
LunarMonths[810] = [ 66, 5, 1966, 6, 19 ];
LunarMonths[811] = [ 66, 6, 1966, 7, 18 ];
LunarMonths[812] = [ 66, 7, 1966, 8, 16 ];
LunarMonths[813] = [ 66, 8, 1966, 9, 15 ];
LunarMonths[814] = [ 66, 9, 1966, 10, 14 ];
LunarMonths[815] = [ 66, 10, 1966, 11, 12 ];
LunarMonths[816] = [ 66, 11, 1966, 12, 12 ];
LunarMonths[817] = [ 66, 12, 1967, 1, 11 ];
LunarMonths[818] = [ 67, 1, 1967, 2, 9 ];
LunarMonths[819] = [ 67, 2, 1967, 3, 11 ];
LunarMonths[820] = [ 67, 3, 1967, 4, 10 ];
LunarMonths[821] = [ 67, 4, 1967, 5, 9 ];
LunarMonths[822] = [ 67, 5, 1967, 6, 8 ];
LunarMonths[823] = [ 67, 6, 1967, 7, 8 ];
LunarMonths[824] = [ 67, 7, 1967, 8, 6 ];
LunarMonths[825] = [ 67, 8, 1967, 9, 4 ];
LunarMonths[826] = [ 67, 9, 1967, 10, 4 ];
LunarMonths[827] = [ 67, 10, 1967, 11, 2 ];
LunarMonths[828] = [ 67, 11, 1967, 12, 2 ];
LunarMonths[829] = [ 67, 12, 1967, 12, 31 ];
LunarMonths[830] = [ 68, 1, 1968, 1, 30 ];
LunarMonths[831] = [ 68, 2, 1968, 2, 28 ];
LunarMonths[832] = [ 68, 3, 1968, 3, 29 ];
LunarMonths[833] = [ 68, 4, 1968, 4, 27 ];
LunarMonths[834] = [ 68, 5, 1968, 5, 27 ];
LunarMonths[835] = [ 68, 6, 1968, 6, 26 ];
LunarMonths[836] = [ 68, 7, 1968, 7, 25 ];
LunarMonths[837] = [ 68, 0, 1968, 8, 24 ];
LunarMonths[838] = [ 68, 8, 1968, 9, 22 ];
LunarMonths[839] = [ 68, 9, 1968, 10, 22 ];
LunarMonths[840] = [ 68, 10, 1968, 11, 20 ];
LunarMonths[841] = [ 68, 11, 1968, 12, 20 ];
LunarMonths[842] = [ 68, 12, 1969, 1, 18 ];
LunarMonths[843] = [ 69, 1, 1969, 2, 17 ];
LunarMonths[844] = [ 69, 2, 1969, 3, 18 ];
LunarMonths[845] = [ 69, 3, 1969, 4, 17 ];
LunarMonths[846] = [ 69, 4, 1969, 5, 16 ];
LunarMonths[847] = [ 69, 5, 1969, 6, 15 ];
LunarMonths[848] = [ 69, 6, 1969, 7, 14 ];
LunarMonths[849] = [ 69, 7, 1969, 8, 13 ];
LunarMonths[850] = [ 69, 8, 1969, 9, 12 ];
LunarMonths[851] = [ 69, 9, 1969, 10, 11 ];
LunarMonths[852] = [ 69, 10, 1969, 11, 10 ];
LunarMonths[853] = [ 69, 11, 1969, 12, 9 ];
LunarMonths[854] = [ 69, 12, 1970, 1, 8 ];
LunarMonths[855] = [ 70, 1, 1970, 2, 6 ];
LunarMonths[856] = [ 70, 2, 1970, 3, 8 ];
LunarMonths[857] = [ 70, 3, 1970, 4, 6 ];
LunarMonths[858] = [ 70, 4, 1970, 5, 5 ];
LunarMonths[859] = [ 70, 5, 1970, 6, 4 ];
LunarMonths[860] = [ 70, 6, 1970, 7, 3 ];
LunarMonths[861] = [ 70, 7, 1970, 8, 2 ];
LunarMonths[862] = [ 70, 8, 1970, 9, 1 ];
LunarMonths[863] = [ 70, 9, 1970, 9, 30 ];
LunarMonths[864] = [ 70, 10, 1970, 10, 30 ];
LunarMonths[865] = [ 70, 11, 1970, 11, 29 ];
LunarMonths[866] = [ 70, 12, 1970, 12, 28 ];
LunarMonths[867] = [ 71, 1, 1971, 1, 27 ];
LunarMonths[868] = [ 71, 2, 1971, 2, 25 ];
LunarMonths[869] = [ 71, 3, 1971, 3, 27 ];
LunarMonths[870] = [ 71, 4, 1971, 4, 25 ];
LunarMonths[871] = [ 71, 5, 1971, 5, 24 ];
LunarMonths[872] = [ 71, 0, 1971, 6, 23 ];
LunarMonths[873] = [ 71, 6, 1971, 7, 22 ];
LunarMonths[874] = [ 71, 7, 1971, 8, 21 ];
LunarMonths[875] = [ 71, 8, 1971, 9, 19 ];
LunarMonths[876] = [ 71, 9, 1971, 10, 19 ];
LunarMonths[877] = [ 71, 10, 1971, 11, 18 ];
LunarMonths[878] = [ 71, 11, 1971, 12, 18 ];
LunarMonths[879] = [ 71, 12, 1972, 1, 16 ];
LunarMonths[880] = [ 72, 1, 1972, 2, 15 ];
LunarMonths[881] = [ 72, 2, 1972, 3, 15 ];
LunarMonths[882] = [ 72, 3, 1972, 4, 14 ];
LunarMonths[883] = [ 72, 4, 1972, 5, 13 ];
LunarMonths[884] = [ 72, 5, 1972, 6, 11 ];
LunarMonths[885] = [ 72, 6, 1972, 7, 11 ];
LunarMonths[886] = [ 72, 7, 1972, 8, 9 ];
LunarMonths[887] = [ 72, 8, 1972, 9, 8 ];
LunarMonths[888] = [ 72, 9, 1972, 10, 7 ];
LunarMonths[889] = [ 72, 10, 1972, 11, 6 ];
LunarMonths[890] = [ 72, 11, 1972, 12, 6 ];
LunarMonths[891] = [ 72, 12, 1973, 1, 4 ];
LunarMonths[892] = [ 73, 1, 1973, 2, 3 ];
LunarMonths[893] = [ 73, 2, 1973, 3, 5 ];
LunarMonths[894] = [ 73, 3, 1973, 4, 3 ];
LunarMonths[895] = [ 73, 4, 1973, 5, 3 ];
LunarMonths[896] = [ 73, 5, 1973, 6, 1 ];
LunarMonths[897] = [ 73, 6, 1973, 6, 30 ];
LunarMonths[898] = [ 73, 7, 1973, 7, 30 ];
LunarMonths[899] = [ 73, 8, 1973, 8, 28 ];
LunarMonths[900] = [ 73, 9, 1973, 9, 26 ];
LunarMonths[901] = [ 73, 10, 1973, 10, 26 ];
LunarMonths[902] = [ 73, 11, 1973, 11, 25 ];
LunarMonths[903] = [ 73, 12, 1973, 12, 24 ];
LunarMonths[904] = [ 74, 1, 1974, 1, 23 ];
LunarMonths[905] = [ 74, 2, 1974, 2, 22 ];
LunarMonths[906] = [ 74, 3, 1974, 3, 24 ];
LunarMonths[907] = [ 74, 4, 1974, 4, 22 ];
LunarMonths[908] = [ 74, 0, 1974, 5, 22 ];
LunarMonths[909] = [ 74, 5, 1974, 6, 20 ];
LunarMonths[910] = [ 74, 6, 1974, 7, 19 ];
LunarMonths[911] = [ 74, 7, 1974, 8, 18 ];
LunarMonths[912] = [ 74, 8, 1974, 9, 16 ];
LunarMonths[913] = [ 74, 9, 1974, 10, 15 ];
LunarMonths[914] = [ 74, 10, 1974, 11, 14 ];
LunarMonths[915] = [ 74, 11, 1974, 12, 14 ];
LunarMonths[916] = [ 74, 12, 1975, 1, 12 ];
LunarMonths[917] = [ 75, 1, 1975, 2, 11 ];
LunarMonths[918] = [ 75, 2, 1975, 3, 13 ];
LunarMonths[919] = [ 75, 3, 1975, 4, 12 ];
LunarMonths[920] = [ 75, 4, 1975, 5, 11 ];
LunarMonths[921] = [ 75, 5, 1975, 6, 10 ];
LunarMonths[922] = [ 75, 6, 1975, 7, 9 ];
LunarMonths[923] = [ 75, 7, 1975, 8, 7 ];
LunarMonths[924] = [ 75, 8, 1975, 9, 6 ];
LunarMonths[925] = [ 75, 9, 1975, 10, 5 ];
LunarMonths[926] = [ 75, 10, 1975, 11, 3 ];
LunarMonths[927] = [ 75, 11, 1975, 12, 3 ];
LunarMonths[928] = [ 75, 12, 1976, 1, 1 ];
LunarMonths[929] = [ 76, 1, 1976, 1, 31 ];
LunarMonths[930] = [ 76, 2, 1976, 3, 1 ];
LunarMonths[931] = [ 76, 3, 1976, 3, 31 ];
LunarMonths[932] = [ 76, 4, 1976, 4, 29 ];
LunarMonths[933] = [ 76, 5, 1976, 5, 29 ];
LunarMonths[934] = [ 76, 6, 1976, 6, 27 ];
LunarMonths[935] = [ 76, 7, 1976, 7, 27 ];
LunarMonths[936] = [ 76, 8, 1976, 8, 25 ];
LunarMonths[937] = [ 76, 0, 1976, 9, 24 ];
LunarMonths[938] = [ 76, 9, 1976, 10, 23 ];
LunarMonths[939] = [ 76, 10, 1976, 11, 21 ];
LunarMonths[940] = [ 76, 11, 1976, 12, 21 ];
LunarMonths[941] = [ 76, 12, 1977, 1, 19 ];
LunarMonths[942] = [ 77, 1, 1977, 2, 18 ];
LunarMonths[943] = [ 77, 2, 1977, 3, 20 ];
LunarMonths[944] = [ 77, 3, 1977, 4, 18 ];
LunarMonths[945] = [ 77, 4, 1977, 5, 18 ];
LunarMonths[946] = [ 77, 5, 1977, 6, 17 ];
LunarMonths[947] = [ 77, 6, 1977, 7, 16 ];
LunarMonths[948] = [ 77, 7, 1977, 8, 15 ];
LunarMonths[949] = [ 77, 8, 1977, 9, 13 ];
LunarMonths[950] = [ 77, 9, 1977, 10, 13 ];
LunarMonths[951] = [ 77, 10, 1977, 11, 11 ];
LunarMonths[952] = [ 77, 11, 1977, 12, 11 ];
LunarMonths[953] = [ 77, 12, 1978, 1, 9 ];
LunarMonths[954] = [ 78, 1, 1978, 2, 7 ];
LunarMonths[955] = [ 78, 2, 1978, 3, 9 ];
LunarMonths[956] = [ 78, 3, 1978, 4, 7 ];
LunarMonths[957] = [ 78, 4, 1978, 5, 7 ];
LunarMonths[958] = [ 78, 5, 1978, 6, 6 ];
LunarMonths[959] = [ 78, 6, 1978, 7, 5 ];
LunarMonths[960] = [ 78, 7, 1978, 8, 4 ];
LunarMonths[961] = [ 78, 8, 1978, 9, 3 ];
LunarMonths[962] = [ 78, 9, 1978, 10, 2 ];
LunarMonths[963] = [ 78, 10, 1978, 11, 1 ];
LunarMonths[964] = [ 78, 11, 1978, 11, 30 ];
LunarMonths[965] = [ 78, 12, 1978, 12, 30 ];
LunarMonths[966] = [ 79, 1, 1979, 1, 28 ];
LunarMonths[967] = [ 79, 2, 1979, 2, 27 ];
LunarMonths[968] = [ 79, 3, 1979, 3, 28 ];
LunarMonths[969] = [ 79, 4, 1979, 4, 26 ];
LunarMonths[970] = [ 79, 5, 1979, 5, 26 ];
LunarMonths[971] = [ 79, 6, 1979, 6, 24 ];
LunarMonths[972] = [ 79, 0, 1979, 7, 24 ];
LunarMonths[973] = [ 79, 7, 1979, 8, 23 ];
LunarMonths[974] = [ 79, 8, 1979, 9, 21 ];
LunarMonths[975] = [ 79, 9, 1979, 10, 21 ];
LunarMonths[976] = [ 79, 10, 1979, 11, 20 ];
LunarMonths[977] = [ 79, 11, 1979, 12, 19 ];
LunarMonths[978] = [ 79, 12, 1980, 1, 18 ];
LunarMonths[979] = [ 80, 1, 1980, 2, 16 ];
LunarMonths[980] = [ 80, 2, 1980, 3, 17 ];
LunarMonths[981] = [ 80, 3, 1980, 4, 15 ];
LunarMonths[982] = [ 80, 4, 1980, 5, 14 ];
LunarMonths[983] = [ 80, 5, 1980, 6, 13 ];
LunarMonths[984] = [ 80, 6, 1980, 7, 12 ];
LunarMonths[985] = [ 80, 7, 1980, 8, 11 ];
LunarMonths[986] = [ 80, 8, 1980, 9, 9 ];
LunarMonths[987] = [ 80, 9, 1980, 10, 9 ];
LunarMonths[988] = [ 80, 10, 1980, 11, 8 ];
LunarMonths[989] = [ 80, 11, 1980, 12, 7 ];
LunarMonths[990] = [ 80, 12, 1981, 1, 6 ];
LunarMonths[991] = [ 81, 1, 1981, 2, 5 ];
LunarMonths[992] = [ 81, 2, 1981, 3, 6 ];
LunarMonths[993] = [ 81, 3, 1981, 4, 5 ];
LunarMonths[994] = [ 81, 4, 1981, 5, 4 ];
LunarMonths[995] = [ 81, 5, 1981, 6, 2 ];
LunarMonths[996] = [ 81, 6, 1981, 7, 2 ];
LunarMonths[997] = [ 81, 7, 1981, 7, 31 ];
LunarMonths[998] = [ 81, 8, 1981, 8, 29 ];
LunarMonths[999] = [ 81, 9, 1981, 9, 28 ];
LunarMonths[1000] = [ 81, 10, 1981, 10, 28 ];
LunarMonths[1001] = [ 81, 11, 1981, 11, 26 ];
LunarMonths[1002] = [ 81, 12, 1981, 12, 26 ];
LunarMonths[1003] = [ 82, 1, 1982, 1, 25 ];
LunarMonths[1004] = [ 82, 2, 1982, 2, 24 ];
LunarMonths[1005] = [ 82, 3, 1982, 3, 25 ];
LunarMonths[1006] = [ 82, 4, 1982, 4, 24 ];
LunarMonths[1007] = [ 82, 0, 1982, 5, 23 ];
LunarMonths[1008] = [ 82, 5, 1982, 6, 21 ];
LunarMonths[1009] = [ 82, 6, 1982, 7, 21 ];
LunarMonths[1010] = [ 82, 7, 1982, 8, 19 ];
LunarMonths[1011] = [ 82, 8, 1982, 9, 17 ];
LunarMonths[1012] = [ 82, 9, 1982, 10, 17 ];
LunarMonths[1013] = [ 82, 10, 1982, 11, 15 ];
LunarMonths[1014] = [ 82, 11, 1982, 12, 15 ];
LunarMonths[1015] = [ 82, 12, 1983, 1, 14 ];
LunarMonths[1016] = [ 83, 1, 1983, 2, 13 ];
LunarMonths[1017] = [ 83, 2, 1983, 3, 15 ];
LunarMonths[1018] = [ 83, 3, 1983, 4, 13 ];
LunarMonths[1019] = [ 83, 4, 1983, 5, 13 ];
LunarMonths[1020] = [ 83, 5, 1983, 6, 11 ];
LunarMonths[1021] = [ 83, 6, 1983, 7, 10 ];
LunarMonths[1022] = [ 83, 7, 1983, 8, 9 ];
LunarMonths[1023] = [ 83, 8, 1983, 9, 7 ];
LunarMonths[1024] = [ 83, 9, 1983, 10, 6 ];
LunarMonths[1025] = [ 83, 10, 1983, 11, 5 ];
LunarMonths[1026] = [ 83, 11, 1983, 12, 4 ];
LunarMonths[1027] = [ 83, 12, 1984, 1, 3 ];
LunarMonths[1028] = [ 84, 1, 1984, 2, 2 ];
LunarMonths[1029] = [ 84, 2, 1984, 3, 3 ];
LunarMonths[1030] = [ 84, 3, 1984, 4, 1 ];
LunarMonths[1031] = [ 84, 4, 1984, 5, 1 ];
LunarMonths[1032] = [ 84, 5, 1984, 5, 31 ];
LunarMonths[1033] = [ 84, 6, 1984, 6, 29 ];
LunarMonths[1034] = [ 84, 7, 1984, 7, 28 ];
LunarMonths[1035] = [ 84, 8, 1984, 8, 27 ];
LunarMonths[1036] = [ 84, 9, 1984, 9, 25 ];
LunarMonths[1037] = [ 84, 10, 1984, 10, 24 ];
LunarMonths[1038] = [ 84, 0, 1984, 11, 23 ];
LunarMonths[1039] = [ 84, 11, 1984, 12, 22 ];
LunarMonths[1040] = [ 84, 12, 1985, 1, 21 ];
LunarMonths[1041] = [ 85, 1, 1985, 2, 20 ];
LunarMonths[1042] = [ 85, 2, 1985, 3, 21 ];
LunarMonths[1043] = [ 85, 3, 1985, 4, 20 ];
LunarMonths[1044] = [ 85, 4, 1985, 5, 20 ];
LunarMonths[1045] = [ 85, 5, 1985, 6, 18 ];
LunarMonths[1046] = [ 85, 6, 1985, 7, 18 ];
LunarMonths[1047] = [ 85, 7, 1985, 8, 16 ];
LunarMonths[1048] = [ 85, 8, 1985, 9, 15 ];
LunarMonths[1049] = [ 85, 9, 1985, 10, 14 ];
LunarMonths[1050] = [ 85, 10, 1985, 11, 12 ];
LunarMonths[1051] = [ 85, 11, 1985, 12, 12 ];
LunarMonths[1052] = [ 85, 12, 1986, 1, 10 ];
LunarMonths[1053] = [ 86, 1, 1986, 2, 9 ];
LunarMonths[1054] = [ 86, 2, 1986, 3, 10 ];
LunarMonths[1055] = [ 86, 3, 1986, 4, 9 ];
LunarMonths[1056] = [ 86, 4, 1986, 5, 9 ];
LunarMonths[1057] = [ 86, 5, 1986, 6, 7 ];
LunarMonths[1058] = [ 86, 6, 1986, 7, 7 ];
LunarMonths[1059] = [ 86, 7, 1986, 8, 6 ];
LunarMonths[1060] = [ 86, 8, 1986, 9, 4 ];
LunarMonths[1061] = [ 86, 9, 1986, 10, 4 ];
LunarMonths[1062] = [ 86, 10, 1986, 11, 2 ];
LunarMonths[1063] = [ 86, 11, 1986, 12, 2 ];
LunarMonths[1064] = [ 86, 12, 1986, 12, 31 ];
LunarMonths[1065] = [ 87, 1, 1987, 1, 29 ];
LunarMonths[1066] = [ 87, 2, 1987, 2, 28 ];
LunarMonths[1067] = [ 87, 3, 1987, 3, 29 ];
LunarMonths[1068] = [ 87, 4, 1987, 4, 28 ];
LunarMonths[1069] = [ 87, 5, 1987, 5, 27 ];
LunarMonths[1070] = [ 87, 6, 1987, 6, 26 ];
LunarMonths[1071] = [ 87, 0, 1987, 7, 26 ];
LunarMonths[1072] = [ 87, 7, 1987, 8, 24 ];
LunarMonths[1073] = [ 87, 8, 1987, 9, 23 ];
LunarMonths[1074] = [ 87, 9, 1987, 10, 23 ];
LunarMonths[1075] = [ 87, 10, 1987, 11, 21 ];
LunarMonths[1076] = [ 87, 11, 1987, 12, 21 ];
LunarMonths[1077] = [ 87, 12, 1988, 1, 19 ];
LunarMonths[1078] = [ 88, 1, 1988, 2, 17 ];
LunarMonths[1079] = [ 88, 2, 1988, 3, 18 ];
LunarMonths[1080] = [ 88, 3, 1988, 4, 16 ];
LunarMonths[1081] = [ 88, 4, 1988, 5, 16 ];
LunarMonths[1082] = [ 88, 5, 1988, 6, 14 ];
LunarMonths[1083] = [ 88, 6, 1988, 7, 14 ];
LunarMonths[1084] = [ 88, 7, 1988, 8, 12 ];
LunarMonths[1085] = [ 88, 8, 1988, 9, 11 ];
LunarMonths[1086] = [ 88, 9, 1988, 10, 11 ];
LunarMonths[1087] = [ 88, 10, 1988, 11, 9 ];
LunarMonths[1088] = [ 88, 11, 1988, 12, 9 ];
LunarMonths[1089] = [ 88, 12, 1989, 1, 8 ];
LunarMonths[1090] = [ 89, 1, 1989, 2, 6 ];
LunarMonths[1091] = [ 89, 2, 1989, 3, 8 ];
LunarMonths[1092] = [ 89, 3, 1989, 4, 6 ];
LunarMonths[1093] = [ 89, 4, 1989, 5, 5 ];
LunarMonths[1094] = [ 89, 5, 1989, 6, 4 ];
LunarMonths[1095] = [ 89, 6, 1989, 7, 3 ];
LunarMonths[1096] = [ 89, 7, 1989, 8, 2 ];
LunarMonths[1097] = [ 89, 8, 1989, 8, 31 ];
LunarMonths[1098] = [ 89, 9, 1989, 9, 30 ];
LunarMonths[1099] = [ 89, 10, 1989, 10, 29 ];
LunarMonths[1100] = [ 89, 11, 1989, 11, 28 ];
LunarMonths[1101] = [ 89, 12, 1989, 12, 28 ];
LunarMonths[1102] = [ 90, 1, 1990, 1, 27 ];
LunarMonths[1103] = [ 90, 2, 1990, 2, 25 ];
LunarMonths[1104] = [ 90, 3, 1990, 3, 27 ];
LunarMonths[1105] = [ 90, 4, 1990, 4, 25 ];
LunarMonths[1106] = [ 90, 5, 1990, 5, 24 ];
LunarMonths[1107] = [ 90, 0, 1990, 6, 23 ];
LunarMonths[1108] = [ 90, 6, 1990, 7, 22 ];
LunarMonths[1109] = [ 90, 7, 1990, 8, 20 ];
LunarMonths[1110] = [ 90, 8, 1990, 9, 19 ];
LunarMonths[1111] = [ 90, 9, 1990, 10, 18 ];
LunarMonths[1112] = [ 90, 10, 1990, 11, 17 ];
LunarMonths[1113] = [ 90, 11, 1990, 12, 17 ];
LunarMonths[1114] = [ 90, 12, 1991, 1, 16 ];
LunarMonths[1115] = [ 91, 1, 1991, 2, 15 ];
LunarMonths[1116] = [ 91, 2, 1991, 3, 16 ];
LunarMonths[1117] = [ 91, 3, 1991, 4, 15 ];
LunarMonths[1118] = [ 91, 4, 1991, 5, 14 ];
LunarMonths[1119] = [ 91, 5, 1991, 6, 12 ];
LunarMonths[1120] = [ 91, 6, 1991, 7, 12 ];
LunarMonths[1121] = [ 91, 7, 1991, 8, 10 ];
LunarMonths[1122] = [ 91, 8, 1991, 9, 8 ];
LunarMonths[1123] = [ 91, 9, 1991, 10, 8 ];
LunarMonths[1124] = [ 91, 10, 1991, 11, 6 ];
LunarMonths[1125] = [ 91, 11, 1991, 12, 6 ];
LunarMonths[1126] = [ 91, 12, 1992, 1, 5 ];
LunarMonths[1127] = [ 92, 1, 1992, 2, 4 ];
LunarMonths[1128] = [ 92, 2, 1992, 3, 4 ];
LunarMonths[1129] = [ 92, 3, 1992, 4, 3 ];
LunarMonths[1130] = [ 92, 4, 1992, 5, 3 ];
LunarMonths[1131] = [ 92, 5, 1992, 6, 1 ];
LunarMonths[1132] = [ 92, 6, 1992, 6, 30 ];
LunarMonths[1133] = [ 92, 7, 1992, 7, 30 ];
LunarMonths[1134] = [ 92, 8, 1992, 8, 28 ];
LunarMonths[1135] = [ 92, 9, 1992, 9, 26 ];
LunarMonths[1136] = [ 92, 10, 1992, 10, 26 ];
LunarMonths[1137] = [ 92, 11, 1992, 11, 24 ];
LunarMonths[1138] = [ 92, 12, 1992, 12, 24 ];
LunarMonths[1139] = [ 93, 1, 1993, 1, 23 ];
LunarMonths[1140] = [ 93, 2, 1993, 2, 21 ];
LunarMonths[1141] = [ 93, 3, 1993, 3, 23 ];
LunarMonths[1142] = [ 93, 0, 1993, 4, 22 ];
LunarMonths[1143] = [ 93, 4, 1993, 5, 21 ];
LunarMonths[1144] = [ 93, 5, 1993, 6, 20 ];
LunarMonths[1145] = [ 93, 6, 1993, 7, 19 ];
LunarMonths[1146] = [ 93, 7, 1993, 8, 18 ];
LunarMonths[1147] = [ 93, 8, 1993, 9, 16 ];
LunarMonths[1148] = [ 93, 9, 1993, 10, 15 ];
LunarMonths[1149] = [ 93, 10, 1993, 11, 14 ];
LunarMonths[1150] = [ 93, 11, 1993, 12, 13 ];
LunarMonths[1151] = [ 93, 12, 1994, 1, 12 ];
LunarMonths[1152] = [ 94, 1, 1994, 2, 10 ];
LunarMonths[1153] = [ 94, 2, 1994, 3, 12 ];
LunarMonths[1154] = [ 94, 3, 1994, 4, 11 ];
LunarMonths[1155] = [ 94, 4, 1994, 5, 11 ];
LunarMonths[1156] = [ 94, 5, 1994, 6, 9 ];
LunarMonths[1157] = [ 94, 6, 1994, 7, 9 ];
LunarMonths[1158] = [ 94, 7, 1994, 8, 7 ];
LunarMonths[1159] = [ 94, 8, 1994, 9, 6 ];
LunarMonths[1160] = [ 94, 9, 1994, 10, 5 ];
LunarMonths[1161] = [ 94, 10, 1994, 11, 3 ];
LunarMonths[1162] = [ 94, 11, 1994, 12, 3 ];
LunarMonths[1163] = [ 94, 12, 1995, 1, 1 ];
LunarMonths[1164] = [ 95, 1, 1995, 1, 31 ];
LunarMonths[1165] = [ 95, 2, 1995, 3, 1 ];
LunarMonths[1166] = [ 95, 3, 1995, 3, 31 ];
LunarMonths[1167] = [ 95, 4, 1995, 4, 30 ];
LunarMonths[1168] = [ 95, 5, 1995, 5, 29 ];
LunarMonths[1169] = [ 95, 6, 1995, 6, 28 ];
LunarMonths[1170] = [ 95, 7, 1995, 7, 27 ];
LunarMonths[1171] = [ 95, 8, 1995, 8, 26 ];
LunarMonths[1172] = [ 95, 0, 1995, 9, 25 ];
LunarMonths[1173] = [ 95, 9, 1995, 10, 24 ];
LunarMonths[1174] = [ 95, 10, 1995, 11, 22 ];
LunarMonths[1175] = [ 95, 11, 1995, 12, 22 ];
LunarMonths[1176] = [ 95, 12, 1996, 1, 20 ];
LunarMonths[1177] = [ 96, 1, 1996, 2, 19 ];
LunarMonths[1178] = [ 96, 2, 1996, 3, 19 ];
LunarMonths[1179] = [ 96, 3, 1996, 4, 18 ];
LunarMonths[1180] = [ 96, 4, 1996, 5, 17 ];
LunarMonths[1181] = [ 96, 5, 1996, 6, 16 ];
LunarMonths[1182] = [ 96, 6, 1996, 7, 16 ];
LunarMonths[1183] = [ 96, 7, 1996, 8, 14 ];
LunarMonths[1184] = [ 96, 8, 1996, 9, 13 ];
LunarMonths[1185] = [ 96, 9, 1996, 10, 12 ];
LunarMonths[1186] = [ 96, 10, 1996, 11, 11 ];
LunarMonths[1187] = [ 96, 11, 1996, 12, 11 ];
LunarMonths[1188] = [ 96, 12, 1997, 1, 9 ];
LunarMonths[1189] = [ 97, 1, 1997, 2, 7 ];
LunarMonths[1190] = [ 97, 2, 1997, 3, 9 ];
LunarMonths[1191] = [ 97, 3, 1997, 4, 7 ];
LunarMonths[1192] = [ 97, 4, 1997, 5, 7 ];
LunarMonths[1193] = [ 97, 5, 1997, 6, 5 ];
LunarMonths[1194] = [ 97, 6, 1997, 7, 5 ];
LunarMonths[1195] = [ 97, 7, 1997, 8, 3 ];
LunarMonths[1196] = [ 97, 8, 1997, 9, 2 ];
LunarMonths[1197] = [ 97, 9, 1997, 10, 2 ];
LunarMonths[1198] = [ 97, 10, 1997, 10, 31 ];
LunarMonths[1199] = [ 97, 11, 1997, 11, 30 ];
LunarMonths[1200] = [ 97, 12, 1997, 12, 30 ];
LunarMonths[1201] = [ 98, 1, 1998, 1, 28 ];
LunarMonths[1202] = [ 98, 2, 1998, 2, 27 ];
LunarMonths[1203] = [ 98, 3, 1998, 3, 28 ];
LunarMonths[1204] = [ 98, 4, 1998, 4, 26 ];
LunarMonths[1205] = [ 98, 5, 1998, 5, 26 ];
LunarMonths[1206] = [ 98, 0, 1998, 6, 24 ];
LunarMonths[1207] = [ 98, 6, 1998, 7, 23 ];
LunarMonths[1208] = [ 98, 7, 1998, 8, 22 ];
LunarMonths[1209] = [ 98, 8, 1998, 9, 21 ];
LunarMonths[1210] = [ 98, 9, 1998, 10, 20 ];
LunarMonths[1211] = [ 98, 10, 1998, 11, 19 ];
LunarMonths[1212] = [ 98, 11, 1998, 12, 19 ];
LunarMonths[1213] = [ 98, 12, 1999, 1, 17 ];
LunarMonths[1214] = [ 99, 1, 1999, 2, 16 ];
LunarMonths[1215] = [ 99, 2, 1999, 3, 18 ];
LunarMonths[1216] = [ 99, 3, 1999, 4, 16 ];
LunarMonths[1217] = [ 99, 4, 1999, 5, 15 ];
LunarMonths[1218] = [ 99, 5, 1999, 6, 14 ];
LunarMonths[1219] = [ 99, 6, 1999, 7, 13 ];
LunarMonths[1220] = [ 99, 7, 1999, 8, 11 ];
LunarMonths[1221] = [ 99, 8, 1999, 9, 10 ];
LunarMonths[1222] = [ 99, 9, 1999, 10, 9 ];
LunarMonths[1223] = [ 99, 10, 1999, 11, 8 ];
LunarMonths[1224] = [ 99, 11, 1999, 12, 8 ];
LunarMonths[1225] = [ 99, 12, 2000, 1, 7 ];
LunarMonths[1226] = [ 100, 1, 2000, 2, 5 ];
LunarMonths[1227] = [ 100, 2, 2000, 3, 6 ];
LunarMonths[1228] = [ 100, 3, 2000, 4, 5 ];
LunarMonths[1229] = [ 100, 4, 2000, 5, 4 ];
LunarMonths[1230] = [ 100, 5, 2000, 6, 2 ];
LunarMonths[1231] = [ 100, 6, 2000, 7, 2 ];
LunarMonths[1232] = [ 100, 7, 2000, 7, 31 ];
LunarMonths[1233] = [ 100, 8, 2000, 8, 29 ];
LunarMonths[1234] = [ 100, 9, 2000, 9, 28 ];
LunarMonths[1235] = [ 100, 10, 2000, 10, 27 ];
LunarMonths[1236] = [ 100, 11, 2000, 11, 26 ];
LunarMonths[1237] = [ 100, 12, 2000, 12, 26 ];
LunarMonths[1238] = [ 101, 1, 2001, 1, 24 ];
LunarMonths[1239] = [ 101, 2, 2001, 2, 23 ];
LunarMonths[1240] = [ 101, 3, 2001, 3, 25 ];
LunarMonths[1241] = [ 101, 4, 2001, 4, 23 ];
LunarMonths[1242] = [ 101, 0, 2001, 5, 23 ];
LunarMonths[1243] = [ 101, 5, 2001, 6, 21 ];
LunarMonths[1244] = [ 101, 6, 2001, 7, 21 ];
LunarMonths[1245] = [ 101, 7, 2001, 8, 19 ];
LunarMonths[1246] = [ 101, 8, 2001, 9, 17 ];
LunarMonths[1247] = [ 101, 9, 2001, 10, 17 ];
LunarMonths[1248] = [ 101, 10, 2001, 11, 15 ];
LunarMonths[1249] = [ 101, 11, 2001, 12, 15 ];
LunarMonths[1250] = [ 101, 12, 2002, 1, 13 ];
LunarMonths[1251] = [ 102, 1, 2002, 2, 12 ];
LunarMonths[1252] = [ 102, 2, 2002, 3, 14 ];
LunarMonths[1253] = [ 102, 3, 2002, 4, 13 ];
LunarMonths[1254] = [ 102, 4, 2002, 5, 12 ];
LunarMonths[1255] = [ 102, 5, 2002, 6, 11 ];
LunarMonths[1256] = [ 102, 6, 2002, 7, 10 ];
LunarMonths[1257] = [ 102, 7, 2002, 8, 9 ];
LunarMonths[1258] = [ 102, 8, 2002, 9, 7 ];
LunarMonths[1259] = [ 102, 9, 2002, 10, 6 ];
LunarMonths[1260] = [ 102, 10, 2002, 11, 5 ];
LunarMonths[1261] = [ 102, 11, 2002, 12, 4 ];
LunarMonths[1262] = [ 102, 12, 2003, 1, 3 ];
LunarMonths[1263] = [ 103, 1, 2003, 2, 1 ];
LunarMonths[1264] = [ 103, 2, 2003, 3, 3 ];
LunarMonths[1265] = [ 103, 3, 2003, 4, 2 ];
LunarMonths[1266] = [ 103, 4, 2003, 5, 1 ];
LunarMonths[1267] = [ 103, 5, 2003, 5, 31 ];
LunarMonths[1268] = [ 103, 6, 2003, 6, 30 ];
LunarMonths[1269] = [ 103, 7, 2003, 7, 29 ];
LunarMonths[1270] = [ 103, 8, 2003, 8, 28 ];
LunarMonths[1271] = [ 103, 9, 2003, 9, 26 ];
LunarMonths[1272] = [ 103, 10, 2003, 10, 25 ];
LunarMonths[1273] = [ 103, 11, 2003, 11, 24 ];
LunarMonths[1274] = [ 103, 12, 2003, 12, 23 ];
LunarMonths[1275] = [ 104, 1, 2004, 1, 22 ];
LunarMonths[1276] = [ 104, 2, 2004, 2, 20 ];
LunarMonths[1277] = [ 104, 0, 2004, 3, 21 ];
LunarMonths[1278] = [ 104, 3, 2004, 4, 19 ];
LunarMonths[1279] = [ 104, 4, 2004, 5, 19 ];
LunarMonths[1280] = [ 104, 5, 2004, 6, 18 ];
LunarMonths[1281] = [ 104, 6, 2004, 7, 17 ];
LunarMonths[1282] = [ 104, 7, 2004, 8, 16 ];
LunarMonths[1283] = [ 104, 8, 2004, 9, 14 ];
LunarMonths[1284] = [ 104, 9, 2004, 10, 14 ];
LunarMonths[1285] = [ 104, 10, 2004, 11, 12 ];
LunarMonths[1286] = [ 104, 11, 2004, 12, 12 ];
LunarMonths[1287] = [ 104, 12, 2005, 1, 10 ];
LunarMonths[1288] = [ 105, 1, 2005, 2, 9 ];
LunarMonths[1289] = [ 105, 2, 2005, 3, 10 ];
LunarMonths[1290] = [ 105, 3, 2005, 4, 9 ];
LunarMonths[1291] = [ 105, 4, 2005, 5, 8 ];
LunarMonths[1292] = [ 105, 5, 2005, 6, 7 ];
LunarMonths[1293] = [ 105, 6, 2005, 7, 6 ];
LunarMonths[1294] = [ 105, 7, 2005, 8, 5 ];
LunarMonths[1295] = [ 105, 8, 2005, 9, 4 ];
LunarMonths[1296] = [ 105, 9, 2005, 10, 3 ];
LunarMonths[1297] = [ 105, 10, 2005, 11, 2 ];
LunarMonths[1298] = [ 105, 11, 2005, 12, 1 ];
LunarMonths[1299] = [ 105, 12, 2005, 12, 31 ];
LunarMonths[1300] = [ 106, 1, 2006, 1, 29 ];
LunarMonths[1301] = [ 106, 2, 2006, 2, 28 ];
LunarMonths[1302] = [ 106, 3, 2006, 3, 29 ];
LunarMonths[1303] = [ 106, 4, 2006, 4, 28 ];
LunarMonths[1304] = [ 106, 5, 2006, 5, 27 ];
LunarMonths[1305] = [ 106, 6, 2006, 6, 26 ];
LunarMonths[1306] = [ 106, 7, 2006, 7, 25 ];
LunarMonths[1307] = [ 106, 0, 2006, 8, 24 ];
LunarMonths[1308] = [ 106, 8, 2006, 9, 22 ];
LunarMonths[1309] = [ 106, 9, 2006, 10, 22 ];
LunarMonths[1310] = [ 106, 10, 2006, 11, 21 ];
LunarMonths[1311] = [ 106, 11, 2006, 12, 20 ];
LunarMonths[1312] = [ 106, 12, 2007, 1, 19 ];
LunarMonths[1313] = [ 107, 1, 2007, 2, 18 ];
LunarMonths[1314] = [ 107, 2, 2007, 3, 19 ];
LunarMonths[1315] = [ 107, 3, 2007, 4, 17 ];
LunarMonths[1316] = [ 107, 4, 2007, 5, 17 ];
LunarMonths[1317] = [ 107, 5, 2007, 6, 15 ];
LunarMonths[1318] = [ 107, 6, 2007, 7, 14 ];
LunarMonths[1319] = [ 107, 7, 2007, 8, 13 ];
LunarMonths[1320] = [ 107, 8, 2007, 9, 11 ];
LunarMonths[1321] = [ 107, 9, 2007, 10, 11 ];
LunarMonths[1322] = [ 107, 10, 2007, 11, 10 ];
LunarMonths[1323] = [ 107, 11, 2007, 12, 10 ];
LunarMonths[1324] = [ 107, 12, 2008, 1, 8 ];
LunarMonths[1325] = [ 108, 1, 2008, 2, 7 ];
LunarMonths[1326] = [ 108, 2, 2008, 3, 8 ];
LunarMonths[1327] = [ 108, 3, 2008, 4, 6 ];
LunarMonths[1328] = [ 108, 4, 2008, 5, 5 ];
LunarMonths[1329] = [ 108, 5, 2008, 6, 4 ];
LunarMonths[1330] = [ 108, 6, 2008, 7, 3 ];
LunarMonths[1331] = [ 108, 7, 2008, 8, 1 ];
LunarMonths[1332] = [ 108, 8, 2008, 8, 31 ];
LunarMonths[1333] = [ 108, 9, 2008, 9, 29 ];
LunarMonths[1334] = [ 108, 10, 2008, 10, 29 ];
LunarMonths[1335] = [ 108, 11, 2008, 11, 28 ];
LunarMonths[1336] = [ 108, 12, 2008, 12, 27 ];
LunarMonths[1337] = [ 109, 1, 2009, 1, 26 ];
LunarMonths[1338] = [ 109, 2, 2009, 2, 25 ];
LunarMonths[1339] = [ 109, 3, 2009, 3, 27 ];
LunarMonths[1340] = [ 109, 4, 2009, 4, 25 ];
LunarMonths[1341] = [ 109, 5, 2009, 5, 24 ];
LunarMonths[1342] = [ 109, 0, 2009, 6, 23 ];
LunarMonths[1343] = [ 109, 6, 2009, 7, 22 ];
LunarMonths[1344] = [ 109, 7, 2009, 8, 20 ];
LunarMonths[1345] = [ 109, 8, 2009, 9, 19 ];
LunarMonths[1346] = [ 109, 9, 2009, 10, 18 ];
LunarMonths[1347] = [ 109, 10, 2009, 11, 17 ];
LunarMonths[1348] = [ 109, 11, 2009, 12, 16 ];
LunarMonths[1349] = [ 109, 12, 2010, 1, 15 ];
LunarMonths[1350] = [ 110, 1, 2010, 2, 14 ];
LunarMonths[1351] = [ 110, 2, 2010, 3, 16 ];
LunarMonths[1352] = [ 110, 3, 2010, 4, 14 ];
LunarMonths[1353] = [ 110, 4, 2010, 5, 14 ];
LunarMonths[1354] = [ 110, 5, 2010, 6, 12 ];
LunarMonths[1355] = [ 110, 6, 2010, 7, 12 ];
LunarMonths[1356] = [ 110, 7, 2010, 8, 10 ];
LunarMonths[1357] = [ 110, 8, 2010, 9, 8 ];
LunarMonths[1358] = [ 110, 9, 2010, 10, 8 ];
LunarMonths[1359] = [ 110, 10, 2010, 11, 6 ];
LunarMonths[1360] = [ 110, 11, 2010, 12, 6 ];
LunarMonths[1361] = [ 110, 12, 2011, 1, 4 ];
LunarMonths[1362] = [ 111, 1, 2011, 2, 3 ];
LunarMonths[1363] = [ 111, 2, 2011, 3, 5 ];
LunarMonths[1364] = [ 111, 3, 2011, 4, 3 ];
LunarMonths[1365] = [ 111, 4, 2011, 5, 3 ];
LunarMonths[1366] = [ 111, 5, 2011, 6, 2 ];
LunarMonths[1367] = [ 111, 6, 2011, 7, 1 ];
LunarMonths[1368] = [ 111, 7, 2011, 7, 31 ];
LunarMonths[1369] = [ 111, 8, 2011, 8, 29 ];
LunarMonths[1370] = [ 111, 9, 2011, 9, 27 ];
LunarMonths[1371] = [ 111, 10, 2011, 10, 27 ];
LunarMonths[1372] = [ 111, 11, 2011, 11, 25 ];
LunarMonths[1373] = [ 111, 12, 2011, 12, 25 ];
LunarMonths[1374] = [ 112, 1, 2012, 1, 23 ];
LunarMonths[1375] = [ 112, 2, 2012, 2, 22 ];
LunarMonths[1376] = [ 112, 3, 2012, 3, 22 ];
LunarMonths[1377] = [ 112, 4, 2012, 4, 21 ];
LunarMonths[1378] = [ 112, 0, 2012, 5, 21 ];
LunarMonths[1379] = [ 112, 5, 2012, 6, 19 ];
LunarMonths[1380] = [ 112, 6, 2012, 7, 19 ];
LunarMonths[1381] = [ 112, 7, 2012, 8, 17 ];
LunarMonths[1382] = [ 112, 8, 2012, 9, 16 ];
LunarMonths[1383] = [ 112, 9, 2012, 10, 15 ];
LunarMonths[1384] = [ 112, 10, 2012, 11, 14 ];
LunarMonths[1385] = [ 112, 11, 2012, 12, 13 ];
LunarMonths[1386] = [ 112, 12, 2013, 1, 12 ];
LunarMonths[1387] = [ 113, 1, 2013, 2, 10 ];
LunarMonths[1388] = [ 113, 2, 2013, 3, 12 ];
LunarMonths[1389] = [ 113, 3, 2013, 4, 10 ];
LunarMonths[1390] = [ 113, 4, 2013, 5, 10 ];
LunarMonths[1391] = [ 113, 5, 2013, 6, 8 ];
LunarMonths[1392] = [ 113, 6, 2013, 7, 8 ];
LunarMonths[1393] = [ 113, 7, 2013, 8, 7 ];
LunarMonths[1394] = [ 113, 8, 2013, 9, 5 ];
LunarMonths[1395] = [ 113, 9, 2013, 10, 5 ];
LunarMonths[1396] = [ 113, 10, 2013, 11, 3 ];
LunarMonths[1397] = [ 113, 11, 2013, 12, 3 ];
LunarMonths[1398] = [ 113, 12, 2014, 1, 1 ];
LunarMonths[1399] = [ 114, 1, 2014, 1, 31 ];
LunarMonths[1400] = [ 114, 2, 2014, 3, 1 ];
LunarMonths[1401] = [ 114, 3, 2014, 3, 31 ];
LunarMonths[1402] = [ 114, 4, 2014, 4, 29 ];
LunarMonths[1403] = [ 114, 5, 2014, 5, 29 ];
LunarMonths[1404] = [ 114, 6, 2014, 6, 27 ];
LunarMonths[1405] = [ 114, 7, 2014, 7, 27 ];
LunarMonths[1406] = [ 114, 8, 2014, 8, 25 ];
LunarMonths[1407] = [ 114, 9, 2014, 9, 24 ];
LunarMonths[1408] = [ 114, 0, 2014, 10, 24 ];
LunarMonths[1409] = [ 114, 10, 2014, 11, 22 ];
LunarMonths[1410] = [ 114, 11, 2014, 12, 22 ];
LunarMonths[1411] = [ 114, 12, 2015, 1, 20 ];
LunarMonths[1412] = [ 115, 1, 2015, 2, 19 ];
LunarMonths[1413] = [ 115, 2, 2015, 3, 20 ];
LunarMonths[1414] = [ 115, 3, 2015, 4, 19 ];
LunarMonths[1415] = [ 115, 4, 2015, 5, 18 ];
LunarMonths[1416] = [ 115, 5, 2015, 6, 16 ];
LunarMonths[1417] = [ 115, 6, 2015, 7, 16 ];
LunarMonths[1418] = [ 115, 7, 2015, 8, 14 ];
LunarMonths[1419] = [ 115, 8, 2015, 9, 13 ];
LunarMonths[1420] = [ 115, 9, 2015, 10, 13 ];
LunarMonths[1421] = [ 115, 10, 2015, 11, 12 ];
LunarMonths[1422] = [ 115, 11, 2015, 12, 11 ];
LunarMonths[1423] = [ 115, 12, 2016, 1, 10 ];
LunarMonths[1424] = [ 116, 1, 2016, 2, 8 ];
LunarMonths[1425] = [ 116, 2, 2016, 3, 9 ];
LunarMonths[1426] = [ 116, 3, 2016, 4, 7 ];
LunarMonths[1427] = [ 116, 4, 2016, 5, 7 ];
LunarMonths[1428] = [ 116, 5, 2016, 6, 5 ];
LunarMonths[1429] = [ 116, 6, 2016, 7, 4 ];
LunarMonths[1430] = [ 116, 7, 2016, 8, 3 ];
LunarMonths[1431] = [ 116, 8, 2016, 9, 1 ];
LunarMonths[1432] = [ 116, 9, 2016, 10, 1 ];
LunarMonths[1433] = [ 116, 10, 2016, 10, 31 ];
LunarMonths[1434] = [ 116, 11, 2016, 11, 29 ];
LunarMonths[1435] = [ 116, 12, 2016, 12, 29 ];
LunarMonths[1436] = [ 117, 1, 2017, 1, 28 ];
LunarMonths[1437] = [ 117, 2, 2017, 2, 26 ];
LunarMonths[1438] = [ 117, 3, 2017, 3, 28 ];
LunarMonths[1439] = [ 117, 4, 2017, 4, 26 ];
LunarMonths[1440] = [ 117, 5, 2017, 5, 26 ];
LunarMonths[1441] = [ 117, 6, 2017, 6, 24 ];
LunarMonths[1442] = [ 117, 0, 2017, 7, 23 ];
LunarMonths[1443] = [ 117, 7, 2017, 8, 22 ];
LunarMonths[1444] = [ 117, 8, 2017, 9, 20 ];
LunarMonths[1445] = [ 117, 9, 2017, 10, 20 ];
LunarMonths[1446] = [ 117, 10, 2017, 11, 18 ];
LunarMonths[1447] = [ 117, 11, 2017, 12, 18 ];
LunarMonths[1448] = [ 117, 12, 2018, 1, 17 ];
LunarMonths[1449] = [ 118, 1, 2018, 2, 16 ];
LunarMonths[1450] = [ 118, 2, 2018, 3, 17 ];
LunarMonths[1451] = [ 118, 3, 2018, 4, 16 ];
LunarMonths[1452] = [ 118, 4, 2018, 5, 15 ];
LunarMonths[1453] = [ 118, 5, 2018, 6, 14 ];
LunarMonths[1454] = [ 118, 6, 2018, 7, 13 ];
LunarMonths[1455] = [ 118, 7, 2018, 8, 11 ];
LunarMonths[1456] = [ 118, 8, 2018, 9, 10 ];
LunarMonths[1457] = [ 118, 9, 2018, 10, 9 ];
LunarMonths[1458] = [ 118, 10, 2018, 11, 8 ];
LunarMonths[1459] = [ 118, 11, 2018, 12, 7 ];
LunarMonths[1460] = [ 118, 12, 2019, 1, 6 ];
LunarMonths[1461] = [ 119, 1, 2019, 2, 5 ];
LunarMonths[1462] = [ 119, 2, 2019, 3, 7 ];
LunarMonths[1463] = [ 119, 3, 2019, 4, 5 ];
LunarMonths[1464] = [ 119, 4, 2019, 5, 5 ];
LunarMonths[1465] = [ 119, 5, 2019, 6, 3 ];
LunarMonths[1466] = [ 119, 6, 2019, 7, 3 ];
LunarMonths[1467] = [ 119, 7, 2019, 8, 1 ];
LunarMonths[1468] = [ 119, 8, 2019, 8, 30 ];
LunarMonths[1469] = [ 119, 9, 2019, 9, 29 ];
LunarMonths[1470] = [ 119, 10, 2019, 10, 28 ];
LunarMonths[1471] = [ 119, 11, 2019, 11, 26 ];
LunarMonths[1472] = [ 119, 12, 2019, 12, 26 ];
LunarMonths[1473] = [ 120, 1, 2020, 1, 25 ];
LunarMonths[1474] = [ 120, 2, 2020, 2, 23 ];
LunarMonths[1475] = [ 120, 3, 2020, 3, 24 ];
LunarMonths[1476] = [ 120, 4, 2020, 4, 23 ];
LunarMonths[1477] = [ 120, 0, 2020, 5, 23 ];
LunarMonths[1478] = [ 120, 5, 2020, 6, 21 ];
LunarMonths[1479] = [ 120, 6, 2020, 7, 21 ];
LunarMonths[1480] = [ 120, 7, 2020, 8, 19 ];
LunarMonths[1481] = [ 120, 8, 2020, 9, 17 ];
LunarMonths[1482] = [ 120, 9, 2020, 10, 17 ];
LunarMonths[1483] = [ 120, 10, 2020, 11, 15 ];
LunarMonths[1484] = [ 120, 11, 2020, 12, 15 ];
LunarMonths[1485] = [ 120, 12, 2021, 1, 13 ];
LunarMonths[1486] = [ 121, 1, 2021, 2, 12 ];
LunarMonths[1487] = [ 121, 2, 2021, 3, 13 ];
LunarMonths[1488] = [ 121, 3, 2021, 4, 12 ];
LunarMonths[1489] = [ 121, 4, 2021, 5, 12 ];
LunarMonths[1490] = [ 121, 5, 2021, 6, 10 ];
LunarMonths[1491] = [ 121, 6, 2021, 7, 10 ];
LunarMonths[1492] = [ 121, 7, 2021, 8, 8 ];
LunarMonths[1493] = [ 121, 8, 2021, 9, 7 ];
LunarMonths[1494] = [ 121, 9, 2021, 10, 6 ];
LunarMonths[1495] = [ 121, 10, 2021, 11, 5 ];
LunarMonths[1496] = [ 121, 11, 2021, 12, 4 ];
LunarMonths[1497] = [ 121, 12, 2022, 1, 3 ];
LunarMonths[1498] = [ 122, 1, 2022, 2, 1 ];
LunarMonths[1499] = [ 122, 2, 2022, 3, 3 ];
LunarMonths[1500] = [ 122, 3, 2022, 4, 1 ];
LunarMonths[1501] = [ 122, 4, 2022, 5, 1 ];
LunarMonths[1502] = [ 122, 5, 2022, 5, 30 ];
LunarMonths[1503] = [ 122, 6, 2022, 6, 29 ];
LunarMonths[1504] = [ 122, 7, 2022, 7, 29 ];
LunarMonths[1505] = [ 122, 8, 2022, 8, 27 ];
LunarMonths[1506] = [ 122, 9, 2022, 9, 26 ];
LunarMonths[1507] = [ 122, 10, 2022, 10, 25 ];
LunarMonths[1508] = [ 122, 11, 2022, 11, 24 ];
LunarMonths[1509] = [ 122, 12, 2022, 12, 23 ];
LunarMonths[1510] = [ 123, 1, 2023, 1, 22 ];
LunarMonths[1511] = [ 123, 2, 2023, 2, 20 ];
LunarMonths[1512] = [ 123, 0, 2023, 3, 22 ];
LunarMonths[1513] = [ 123, 3, 2023, 4, 20 ];
LunarMonths[1514] = [ 123, 4, 2023, 5, 19 ];
LunarMonths[1515] = [ 123, 5, 2023, 6, 18 ];
LunarMonths[1516] = [ 123, 6, 2023, 7, 18 ];
LunarMonths[1517] = [ 123, 7, 2023, 8, 16 ];
LunarMonths[1518] = [ 123, 8, 2023, 9, 15 ];
LunarMonths[1519] = [ 123, 9, 2023, 10, 15 ];
LunarMonths[1520] = [ 123, 10, 2023, 11, 13 ];
LunarMonths[1521] = [ 123, 11, 2023, 12, 13 ];
LunarMonths[1522] = [ 123, 12, 2024, 1, 11 ];
LunarMonths[1523] = [ 124, 1, 2024, 2, 10 ];
LunarMonths[1524] = [ 124, 2, 2024, 3, 10 ];
LunarMonths[1525] = [ 124, 3, 2024, 4, 9 ];
LunarMonths[1526] = [ 124, 4, 2024, 5, 8 ];
LunarMonths[1527] = [ 124, 5, 2024, 6, 6 ];
LunarMonths[1528] = [ 124, 6, 2024, 7, 6 ];
LunarMonths[1529] = [ 124, 7, 2024, 8, 4 ];
LunarMonths[1530] = [ 124, 8, 2024, 9, 3 ];
LunarMonths[1531] = [ 124, 9, 2024, 10, 3 ];
LunarMonths[1532] = [ 124, 10, 2024, 11, 1 ];
LunarMonths[1533] = [ 124, 11, 2024, 12, 1 ];
LunarMonths[1534] = [ 124, 12, 2024, 12, 31 ];
LunarMonths[1535] = [ 125, 1, 2025, 1, 29 ];
LunarMonths[1536] = [ 125, 2, 2025, 2, 28 ];
LunarMonths[1537] = [ 125, 3, 2025, 3, 29 ];
LunarMonths[1538] = [ 125, 4, 2025, 4, 28 ];
LunarMonths[1539] = [ 125, 5, 2025, 5, 27 ];
LunarMonths[1540] = [ 125, 6, 2025, 6, 25 ];
LunarMonths[1541] = [ 125, 0, 2025, 7, 25 ];
LunarMonths[1542] = [ 125, 7, 2025, 8, 23 ];
LunarMonths[1543] = [ 125, 8, 2025, 9, 22 ];
LunarMonths[1544] = [ 125, 9, 2025, 10, 21 ];
LunarMonths[1545] = [ 125, 10, 2025, 11, 20 ];
LunarMonths[1546] = [ 125, 11, 2025, 12, 20 ];
LunarMonths[1547] = [ 125, 12, 2026, 1, 19 ];
LunarMonths[1548] = [ 126, 1, 2026, 2, 17 ];
LunarMonths[1549] = [ 126, 2, 2026, 3, 19 ];
LunarMonths[1550] = [ 126, 3, 2026, 4, 17 ];
LunarMonths[1551] = [ 126, 4, 2026, 5, 17 ];
LunarMonths[1552] = [ 126, 5, 2026, 6, 15 ];
LunarMonths[1553] = [ 126, 6, 2026, 7, 14 ];
LunarMonths[1554] = [ 126, 7, 2026, 8, 13 ];
LunarMonths[1555] = [ 126, 8, 2026, 9, 11 ];
LunarMonths[1556] = [ 126, 9, 2026, 10, 10 ];
LunarMonths[1557] = [ 126, 10, 2026, 11, 9 ];
LunarMonths[1558] = [ 126, 11, 2026, 12, 9 ];
LunarMonths[1559] = [ 126, 12, 2027, 1, 8 ];
LunarMonths[1560] = [ 127, 1, 2027, 2, 6 ];
LunarMonths[1561] = [ 127, 2, 2027, 3, 8 ];
LunarMonths[1562] = [ 127, 3, 2027, 4, 7 ];
LunarMonths[1563] = [ 127, 4, 2027, 5, 6 ];
LunarMonths[1564] = [ 127, 5, 2027, 6, 5 ];
LunarMonths[1565] = [ 127, 6, 2027, 7, 4 ];
LunarMonths[1566] = [ 127, 7, 2027, 8, 2 ];
LunarMonths[1567] = [ 127, 8, 2027, 9, 1 ];
LunarMonths[1568] = [ 127, 9, 2027, 9, 30 ];
LunarMonths[1569] = [ 127, 10, 2027, 10, 29 ];
LunarMonths[1570] = [ 127, 11, 2027, 11, 28 ];
LunarMonths[1571] = [ 127, 12, 2027, 12, 28 ];
LunarMonths[1572] = [ 128, 1, 2028, 1, 26 ];
LunarMonths[1573] = [ 128, 2, 2028, 2, 25 ];
LunarMonths[1574] = [ 128, 3, 2028, 3, 26 ];
LunarMonths[1575] = [ 128, 4, 2028, 4, 25 ];
LunarMonths[1576] = [ 128, 5, 2028, 5, 24 ];
LunarMonths[1577] = [ 128, 0, 2028, 6, 23 ];
LunarMonths[1578] = [ 128, 6, 2028, 7, 22 ];
LunarMonths[1579] = [ 128, 7, 2028, 8, 20 ];
LunarMonths[1580] = [ 128, 8, 2028, 9, 19 ];
LunarMonths[1581] = [ 128, 9, 2028, 10, 18 ];
LunarMonths[1582] = [ 128, 10, 2028, 11, 16 ];
LunarMonths[1583] = [ 128, 11, 2028, 12, 16 ];
LunarMonths[1584] = [ 128, 12, 2029, 1, 15 ];
LunarMonths[1585] = [ 129, 1, 2029, 2, 13 ];
LunarMonths[1586] = [ 129, 2, 2029, 3, 15 ];
LunarMonths[1587] = [ 129, 3, 2029, 4, 14 ];
LunarMonths[1588] = [ 129, 4, 2029, 5, 13 ];
LunarMonths[1589] = [ 129, 5, 2029, 6, 12 ];
LunarMonths[1590] = [ 129, 6, 2029, 7, 11 ];
LunarMonths[1591] = [ 129, 7, 2029, 8, 10 ];
LunarMonths[1592] = [ 129, 8, 2029, 9, 8 ];
LunarMonths[1593] = [ 129, 9, 2029, 10, 8 ];
LunarMonths[1594] = [ 129, 10, 2029, 11, 6 ];
LunarMonths[1595] = [ 129, 11, 2029, 12, 5 ];
LunarMonths[1596] = [ 129, 12, 2030, 1, 4 ];
LunarMonths[1597] = [ 130, 1, 2030, 2, 3 ];
LunarMonths[1598] = [ 130, 2, 2030, 3, 4 ];
LunarMonths[1599] = [ 130, 3, 2030, 4, 3 ];
LunarMonths[1600] = [ 130, 4, 2030, 5, 2 ];
LunarMonths[1601] = [ 130, 5, 2030, 6, 1 ];
LunarMonths[1602] = [ 130, 6, 2030, 7, 1 ];
LunarMonths[1603] = [ 130, 7, 2030, 7, 30 ];
LunarMonths[1604] = [ 130, 8, 2030, 8, 29 ];
LunarMonths[1605] = [ 130, 9, 2030, 9, 27 ];
LunarMonths[1606] = [ 130, 10, 2030, 10, 27 ];
LunarMonths[1607] = [ 130, 11, 2030, 11, 25 ];
LunarMonths[1608] = [ 130, 12, 2030, 12, 25 ];
LunarMonths[1609] = [ 131, 1, 2031, 1, 23 ];
LunarMonths[1610] = [ 131, 2, 2031, 2, 21 ];
LunarMonths[1611] = [ 131, 3, 2031, 3, 23 ];
LunarMonths[1612] = [ 131, 0, 2031, 4, 22 ];
LunarMonths[1613] = [ 131, 4, 2031, 5, 21 ];
LunarMonths[1614] = [ 131, 5, 2031, 6, 20 ];
LunarMonths[1615] = [ 131, 6, 2031, 7, 19 ];
LunarMonths[1616] = [ 131, 7, 2031, 8, 18 ];
LunarMonths[1617] = [ 131, 8, 2031, 9, 17 ];
LunarMonths[1618] = [ 131, 9, 2031, 10, 16 ];
LunarMonths[1619] = [ 131, 10, 2031, 11, 15 ];
LunarMonths[1620] = [ 131, 11, 2031, 12, 14 ];
LunarMonths[1621] = [ 131, 12, 2032, 1, 13 ];
LunarMonths[1622] = [ 132, 1, 2032, 2, 11 ];
LunarMonths[1623] = [ 132, 2, 2032, 3, 12 ];
LunarMonths[1624] = [ 132, 3, 2032, 4, 10 ];
LunarMonths[1625] = [ 132, 4, 2032, 5, 9 ];
LunarMonths[1626] = [ 132, 5, 2032, 6, 8 ];
LunarMonths[1627] = [ 132, 6, 2032, 7, 7 ];
LunarMonths[1628] = [ 132, 7, 2032, 8, 6 ];
LunarMonths[1629] = [ 132, 8, 2032, 9, 5 ];
LunarMonths[1630] = [ 132, 9, 2032, 10, 4 ];
LunarMonths[1631] = [ 132, 10, 2032, 11, 3 ];
LunarMonths[1632] = [ 132, 11, 2032, 12, 3 ];
LunarMonths[1633] = [ 132, 12, 2033, 1, 1 ];
LunarMonths[1634] = [ 133, 1, 2033, 1, 31 ];
LunarMonths[1635] = [ 133, 2, 2033, 3, 1 ];
LunarMonths[1636] = [ 133, 3, 2033, 3, 31 ];
LunarMonths[1637] = [ 133, 4, 2033, 4, 29 ];
LunarMonths[1638] = [ 133, 5, 2033, 5, 28 ];
LunarMonths[1639] = [ 133, 6, 2033, 6, 27 ];
LunarMonths[1640] = [ 133, 7, 2033, 7, 26 ];
LunarMonths[1641] = [ 133, 8, 2033, 8, 25 ];
LunarMonths[1642] = [ 133, 9, 2033, 9, 23 ];
LunarMonths[1643] = [ 133, 10, 2033, 10, 23 ];
LunarMonths[1644] = [ 133, 11, 2033, 11, 22 ];
LunarMonths[1645] = [ 133, 0, 2033, 12, 22 ];
LunarMonths[1646] = [ 133, 12, 2034, 1, 20 ];
LunarMonths[1647] = [ 134, 1, 2034, 2, 19 ];
LunarMonths[1648] = [ 134, 2, 2034, 3, 20 ];
LunarMonths[1649] = [ 134, 3, 2034, 4, 19 ];
LunarMonths[1650] = [ 134, 4, 2034, 5, 18 ];
LunarMonths[1651] = [ 134, 5, 2034, 6, 16 ];
LunarMonths[1652] = [ 134, 6, 2034, 7, 16 ];
LunarMonths[1653] = [ 134, 7, 2034, 8, 14 ];
LunarMonths[1654] = [ 134, 8, 2034, 9, 13 ];
LunarMonths[1655] = [ 134, 9, 2034, 10, 12 ];
LunarMonths[1656] = [ 134, 10, 2034, 11, 11 ];
LunarMonths[1657] = [ 134, 11, 2034, 12, 11 ];
LunarMonths[1658] = [ 134, 12, 2035, 1, 9 ];
LunarMonths[1659] = [ 135, 1, 2035, 2, 8 ];
LunarMonths[1660] = [ 135, 2, 2035, 3, 10 ];
LunarMonths[1661] = [ 135, 3, 2035, 4, 8 ];
LunarMonths[1662] = [ 135, 4, 2035, 5, 8 ];
LunarMonths[1663] = [ 135, 5, 2035, 6, 6 ];
LunarMonths[1664] = [ 135, 6, 2035, 7, 5 ];
LunarMonths[1665] = [ 135, 7, 2035, 8, 4 ];
LunarMonths[1666] = [ 135, 8, 2035, 9, 2 ];
LunarMonths[1667] = [ 135, 9, 2035, 10, 1 ];
LunarMonths[1668] = [ 135, 10, 2035, 10, 31 ];
LunarMonths[1669] = [ 135, 11, 2035, 11, 30 ];
LunarMonths[1670] = [ 135, 12, 2035, 12, 29 ];
LunarMonths[1671] = [ 136, 1, 2036, 1, 28 ];
LunarMonths[1672] = [ 136, 2, 2036, 2, 27 ];
LunarMonths[1673] = [ 136, 3, 2036, 3, 28 ];
LunarMonths[1674] = [ 136, 4, 2036, 4, 26 ];
LunarMonths[1675] = [ 136, 5, 2036, 5, 26 ];
LunarMonths[1676] = [ 136, 6, 2036, 6, 24 ];
LunarMonths[1677] = [ 136, 0, 2036, 7, 23 ];
LunarMonths[1678] = [ 136, 7, 2036, 8, 22 ];
LunarMonths[1679] = [ 136, 8, 2036, 9, 20 ];
LunarMonths[1680] = [ 136, 9, 2036, 10, 19 ];
LunarMonths[1681] = [ 136, 10, 2036, 11, 18 ];
LunarMonths[1682] = [ 136, 11, 2036, 12, 17 ];
LunarMonths[1683] = [ 136, 12, 2037, 1, 16 ];
LunarMonths[1684] = [ 137, 1, 2037, 2, 15 ];
LunarMonths[1685] = [ 137, 2, 2037, 3, 17 ];
LunarMonths[1686] = [ 137, 3, 2037, 4, 16 ];
LunarMonths[1687] = [ 137, 4, 2037, 5, 15 ];
LunarMonths[1688] = [ 137, 5, 2037, 6, 14 ];
LunarMonths[1689] = [ 137, 6, 2037, 7, 13 ];
LunarMonths[1690] = [ 137, 7, 2037, 8, 11 ];
LunarMonths[1691] = [ 137, 8, 2037, 9, 10 ];
LunarMonths[1692] = [ 137, 9, 2037, 10, 9 ];
LunarMonths[1693] = [ 137, 10, 2037, 11, 7 ];
LunarMonths[1694] = [ 137, 11, 2037, 12, 7 ];
LunarMonths[1695] = [ 137, 12, 2038, 1, 5 ];
LunarMonths[1696] = [ 138, 1, 2038, 2, 4 ];
LunarMonths[1697] = [ 138, 2, 2038, 3, 6 ];
LunarMonths[1698] = [ 138, 3, 2038, 4, 5 ];
LunarMonths[1699] = [ 138, 4, 2038, 5, 4 ];
LunarMonths[1700] = [ 138, 5, 2038, 6, 3 ];
LunarMonths[1701] = [ 138, 6, 2038, 7, 2 ];
LunarMonths[1702] = [ 138, 7, 2038, 8, 1 ];
LunarMonths[1703] = [ 138, 8, 2038, 8, 30 ];
LunarMonths[1704] = [ 138, 9, 2038, 9, 29 ];
LunarMonths[1705] = [ 138, 10, 2038, 10, 28 ];
LunarMonths[1706] = [ 138, 11, 2038, 11, 26 ];
LunarMonths[1707] = [ 138, 12, 2038, 12, 26 ];
LunarMonths[1708] = [ 139, 1, 2039, 1, 24 ];
LunarMonths[1709] = [ 139, 2, 2039, 2, 23 ];
LunarMonths[1710] = [ 139, 3, 2039, 3, 25 ];
LunarMonths[1711] = [ 139, 4, 2039, 4, 23 ];
LunarMonths[1712] = [ 139, 5, 2039, 5, 23 ];
LunarMonths[1713] = [ 139, 0, 2039, 6, 22 ];
LunarMonths[1714] = [ 139, 6, 2039, 7, 21 ];
LunarMonths[1715] = [ 139, 7, 2039, 8, 20 ];
LunarMonths[1716] = [ 139, 8, 2039, 9, 18 ];
LunarMonths[1717] = [ 139, 9, 2039, 10, 18 ];
LunarMonths[1718] = [ 139, 10, 2039, 11, 16 ];
LunarMonths[1719] = [ 139, 11, 2039, 12, 16 ];
LunarMonths[1720] = [ 139, 12, 2040, 1, 14 ];
LunarMonths[1721] = [ 140, 1, 2040, 2, 12 ];
LunarMonths[1722] = [ 140, 2, 2040, 3, 13 ];
LunarMonths[1723] = [ 140, 3, 2040, 4, 11 ];
LunarMonths[1724] = [ 140, 4, 2040, 5, 11 ];
LunarMonths[1725] = [ 140, 5, 2040, 6, 10 ];
LunarMonths[1726] = [ 140, 6, 2040, 7, 9 ];
LunarMonths[1727] = [ 140, 7, 2040, 8, 8 ];
LunarMonths[1728] = [ 140, 8, 2040, 9, 6 ];
LunarMonths[1729] = [ 140, 9, 2040, 10, 6 ];
LunarMonths[1730] = [ 140, 10, 2040, 11, 5 ];
LunarMonths[1731] = [ 140, 11, 2040, 12, 4 ];
LunarMonths[1732] = [ 140, 12, 2041, 1, 3 ];
LunarMonths[1733] = [ 141, 1, 2041, 2, 1 ];
LunarMonths[1734] = [ 141, 2, 2041, 3, 2 ];
LunarMonths[1735] = [ 141, 3, 2041, 4, 1 ];
LunarMonths[1736] = [ 141, 4, 2041, 4, 30 ];
LunarMonths[1737] = [ 141, 5, 2041, 5, 30 ];
LunarMonths[1738] = [ 141, 6, 2041, 6, 28 ];
LunarMonths[1739] = [ 141, 7, 2041, 7, 28 ];
LunarMonths[1740] = [ 141, 8, 2041, 8, 27 ];
LunarMonths[1741] = [ 141, 9, 2041, 9, 25 ];
LunarMonths[1742] = [ 141, 10, 2041, 10, 25 ];
LunarMonths[1743] = [ 141, 11, 2041, 11, 24 ];
LunarMonths[1744] = [ 141, 12, 2041, 12, 23 ];
LunarMonths[1745] = [ 142, 1, 2042, 1, 22 ];
LunarMonths[1746] = [ 142, 2, 2042, 2, 20 ];
LunarMonths[1747] = [ 142, 0, 2042, 3, 22 ];
LunarMonths[1748] = [ 142, 3, 2042, 4, 20 ];
LunarMonths[1749] = [ 142, 4, 2042, 5, 19 ];
LunarMonths[1750] = [ 142, 5, 2042, 6, 18 ];
LunarMonths[1751] = [ 142, 6, 2042, 7, 17 ];
LunarMonths[1752] = [ 142, 7, 2042, 8, 16 ];
LunarMonths[1753] = [ 142, 8, 2042, 9, 14 ];
LunarMonths[1754] = [ 142, 9, 2042, 10, 14 ];
LunarMonths[1755] = [ 142, 10, 2042, 11, 13 ];
LunarMonths[1756] = [ 142, 11, 2042, 12, 12 ];
LunarMonths[1757] = [ 142, 12, 2043, 1, 11 ];
LunarMonths[1758] = [ 143, 1, 2043, 2, 10 ];
LunarMonths[1759] = [ 143, 2, 2043, 3, 11 ];
LunarMonths[1760] = [ 143, 3, 2043, 4, 10 ];
LunarMonths[1761] = [ 143, 4, 2043, 5, 9 ];
LunarMonths[1762] = [ 143, 5, 2043, 6, 7 ];
LunarMonths[1763] = [ 143, 6, 2043, 7, 7 ];
LunarMonths[1764] = [ 143, 7, 2043, 8, 5 ];
LunarMonths[1765] = [ 143, 8, 2043, 9, 3 ];
LunarMonths[1766] = [ 143, 9, 2043, 10, 3 ];
LunarMonths[1767] = [ 143, 10, 2043, 11, 2 ];
LunarMonths[1768] = [ 143, 11, 2043, 12, 1 ];
LunarMonths[1769] = [ 143, 12, 2043, 12, 31 ];
LunarMonths[1770] = [ 144, 1, 2044, 1, 30 ];
LunarMonths[1771] = [ 144, 2, 2044, 2, 29 ];
LunarMonths[1772] = [ 144, 3, 2044, 3, 29 ];
LunarMonths[1773] = [ 144, 4, 2044, 4, 28 ];
LunarMonths[1774] = [ 144, 5, 2044, 5, 27 ];
LunarMonths[1775] = [ 144, 6, 2044, 6, 25 ];
LunarMonths[1776] = [ 144, 7, 2044, 7, 25 ];
LunarMonths[1777] = [ 144, 0, 2044, 8, 23 ];
LunarMonths[1778] = [ 144, 8, 2044, 9, 21 ];
LunarMonths[1779] = [ 144, 9, 2044, 10, 21 ];
LunarMonths[1780] = [ 144, 10, 2044, 11, 19 ];
LunarMonths[1781] = [ 144, 11, 2044, 12, 19 ];
LunarMonths[1782] = [ 144, 12, 2045, 1, 18 ];
LunarMonths[1783] = [ 145, 1, 2045, 2, 17 ];
LunarMonths[1784] = [ 145, 2, 2045, 3, 19 ];
LunarMonths[1785] = [ 145, 3, 2045, 4, 17 ];
LunarMonths[1786] = [ 145, 4, 2045, 5, 17 ];
LunarMonths[1787] = [ 145, 5, 2045, 6, 15 ];
LunarMonths[1788] = [ 145, 6, 2045, 7, 14 ];
LunarMonths[1789] = [ 145, 7, 2045, 8, 13 ];
LunarMonths[1790] = [ 145, 8, 2045, 9, 11 ];
LunarMonths[1791] = [ 145, 9, 2045, 10, 10 ];
LunarMonths[1792] = [ 145, 10, 2045, 11, 9 ];
LunarMonths[1793] = [ 145, 11, 2045, 12, 8 ];
LunarMonths[1794] = [ 145, 12, 2046, 1, 7 ];
LunarMonths[1795] = [ 146, 1, 2046, 2, 6 ];
LunarMonths[1796] = [ 146, 2, 2046, 3, 8 ];
LunarMonths[1797] = [ 146, 3, 2046, 4, 6 ];
LunarMonths[1798] = [ 146, 4, 2046, 5, 6 ];
LunarMonths[1799] = [ 146, 5, 2046, 6, 4 ];
LunarMonths[1800] = [ 146, 6, 2046, 7, 4 ];
LunarMonths[1801] = [ 146, 7, 2046, 8, 2 ];
LunarMonths[1802] = [ 146, 8, 2046, 9, 1 ];
LunarMonths[1803] = [ 146, 9, 2046, 9, 30 ];
LunarMonths[1804] = [ 146, 10, 2046, 10, 29 ];
LunarMonths[1805] = [ 146, 11, 2046, 11, 28 ];
LunarMonths[1806] = [ 146, 12, 2046, 12, 27 ];
LunarMonths[1807] = [ 147, 1, 2047, 1, 26 ];
LunarMonths[1808] = [ 147, 2, 2047, 2, 25 ];
LunarMonths[1809] = [ 147, 3, 2047, 3, 26 ];
LunarMonths[1810] = [ 147, 4, 2047, 4, 25 ];
LunarMonths[1811] = [ 147, 5, 2047, 5, 25 ];
LunarMonths[1812] = [ 147, 0, 2047, 6, 23 ];
LunarMonths[1813] = [ 147, 6, 2047, 7, 23 ];
LunarMonths[1814] = [ 147, 7, 2047, 8, 21 ];
LunarMonths[1815] = [ 147, 8, 2047, 9, 20 ];
LunarMonths[1816] = [ 147, 9, 2047, 10, 19 ];
LunarMonths[1817] = [ 147, 10, 2047, 11, 17 ];
LunarMonths[1818] = [ 147, 11, 2047, 12, 17 ];
LunarMonths[1819] = [ 147, 12, 2048, 1, 15 ];
LunarMonths[1820] = [ 148, 1, 2048, 2, 14 ];
LunarMonths[1821] = [ 148, 2, 2048, 3, 14 ];
LunarMonths[1822] = [ 148, 3, 2048, 4, 13 ];
LunarMonths[1823] = [ 148, 4, 2048, 5, 13 ];
LunarMonths[1824] = [ 148, 5, 2048, 6, 11 ];
LunarMonths[1825] = [ 148, 6, 2048, 7, 11 ];
LunarMonths[1826] = [ 148, 7, 2048, 8, 10 ];
LunarMonths[1827] = [ 148, 8, 2048, 9, 8 ];
LunarMonths[1828] = [ 148, 9, 2048, 10, 8 ];
LunarMonths[1829] = [ 148, 10, 2048, 11, 6 ];
LunarMonths[1830] = [ 148, 11, 2048, 12, 5 ];
LunarMonths[1831] = [ 148, 12, 2049, 1, 4 ];
LunarMonths[1832] = [ 149, 1, 2049, 2, 2 ];
LunarMonths[1833] = [ 149, 2, 2049, 3, 4 ];
LunarMonths[1834] = [ 149, 3, 2049, 4, 2 ];
LunarMonths[1835] = [ 149, 4, 2049, 5, 2 ];
LunarMonths[1836] = [ 149, 5, 2049, 5, 31 ];
LunarMonths[1837] = [ 149, 6, 2049, 6, 30 ];
LunarMonths[1838] = [ 149, 7, 2049, 7, 30 ];
LunarMonths[1839] = [ 149, 8, 2049, 8, 28 ];
LunarMonths[1840] = [ 149, 9, 2049, 9, 27 ];
LunarMonths[1841] = [ 149, 10, 2049, 10, 27 ];
LunarMonths[1842] = [ 149, 11, 2049, 11, 25 ];
LunarMonths[1843] = [ 149, 12, 2049, 12, 25 ];
LunarMonths[1844] = [ 150, 1, 2050, 1, 23 ];
LunarMonths[1845] = [ 150, 2, 2050, 2, 21 ];
LunarMonths[1846] = [ 150, 3, 2050, 3, 23 ];
LunarMonths[1847] = [ 150, 0, 2050, 4, 21 ];
LunarMonths[1848] = [ 150, 4, 2050, 5, 21 ];
LunarMonths[1849] = [ 150, 5, 2050, 6, 19 ];
LunarMonths[1850] = [ 150, 6, 2050, 7, 19 ];
LunarMonths[1851] = [ 150, 7, 2050, 8, 17 ];
LunarMonths[1852] = [ 150, 8, 2050, 9, 16 ];
LunarMonths[1853] = [ 150, 9, 2050, 10, 16 ];
LunarMonths[1854] = [ 150, 10, 2050, 11, 14 ];
LunarMonths[1855] = [ 150, 11, 2050, 12, 14 ];
LunarMonths[1856] = [ 150, 12, 2051, 1, 13 ];
LunarMonths[1857] = [ 151, 1, 2051, 2, 11 ];
LunarMonths[1858] = [ 151, 2, 2051, 3, 13 ];
LunarMonths[1859] = [ 151, 3, 2051, 4, 11 ];
LunarMonths[1860] = [ 151, 4, 2051, 5, 10 ];
LunarMonths[1861] = [ 151, 5, 2051, 6, 9 ];
LunarMonths[1862] = [ 151, 6, 2051, 7, 8 ];
LunarMonths[1863] = [ 151, 7, 2051, 8, 6 ];
LunarMonths[1864] = [ 151, 8, 2051, 9, 5 ];
LunarMonths[1865] = [ 151, 9, 2051, 10, 5 ];
LunarMonths[1866] = [ 151, 10, 2051, 11, 3 ];
LunarMonths[1867] = [ 151, 11, 2051, 12, 3 ];
LunarMonths[1868] = [ 151, 12, 2052, 1, 2 ];
LunarMonths[1869] = [ 152, 1, 2052, 2, 1 ];
LunarMonths[1870] = [ 152, 2, 2052, 3, 1 ];
LunarMonths[1871] = [ 152, 3, 2052, 3, 31 ];
LunarMonths[1872] = [ 152, 4, 2052, 4, 29 ];
LunarMonths[1873] = [ 152, 5, 2052, 5, 28 ];
LunarMonths[1874] = [ 152, 6, 2052, 6, 27 ];
LunarMonths[1875] = [ 152, 7, 2052, 7, 26 ];
LunarMonths[1876] = [ 152, 8, 2052, 8, 24 ];
LunarMonths[1877] = [ 152, 0, 2052, 9, 23 ];
LunarMonths[1878] = [ 152, 9, 2052, 10, 22 ];
LunarMonths[1879] = [ 152, 10, 2052, 11, 21 ];
LunarMonths[1880] = [ 152, 11, 2052, 12, 21 ];
LunarMonths[1881] = [ 152, 12, 2053, 1, 20 ];
LunarMonths[1882] = [ 153, 1, 2053, 2, 19 ];
LunarMonths[1883] = [ 153, 2, 2053, 3, 20 ];
LunarMonths[1884] = [ 153, 3, 2053, 4, 19 ];
LunarMonths[1885] = [ 153, 4, 2053, 5, 18 ];
LunarMonths[1886] = [ 153, 5, 2053, 6, 16 ];
LunarMonths[1887] = [ 153, 6, 2053, 7, 16 ];
LunarMonths[1888] = [ 153, 7, 2053, 8, 14 ];
LunarMonths[1889] = [ 153, 8, 2053, 9, 12 ];
LunarMonths[1890] = [ 153, 9, 2053, 10, 12 ];
LunarMonths[1891] = [ 153, 10, 2053, 11, 10 ];
LunarMonths[1892] = [ 153, 11, 2053, 12, 10 ];
LunarMonths[1893] = [ 153, 12, 2054, 1, 9 ];
LunarMonths[1894] = [ 154, 1, 2054, 2, 8 ];
LunarMonths[1895] = [ 154, 2, 2054, 3, 9 ];
LunarMonths[1896] = [ 154, 3, 2054, 4, 8 ];
LunarMonths[1897] = [ 154, 4, 2054, 5, 8 ];
LunarMonths[1898] = [ 154, 5, 2054, 6, 6 ];
LunarMonths[1899] = [ 154, 6, 2054, 7, 5 ];
LunarMonths[1900] = [ 154, 7, 2054, 8, 4 ];
LunarMonths[1901] = [ 154, 8, 2054, 9, 2 ];
LunarMonths[1902] = [ 154, 9, 2054, 10, 1 ];
LunarMonths[1903] = [ 154, 10, 2054, 10, 31 ];
LunarMonths[1904] = [ 154, 11, 2054, 11, 29 ];
LunarMonths[1905] = [ 154, 12, 2054, 12, 29 ];
LunarMonths[1906] = [ 155, 1, 2055, 1, 28 ];
LunarMonths[1907] = [ 155, 2, 2055, 2, 26 ];
LunarMonths[1908] = [ 155, 3, 2055, 3, 28 ];
LunarMonths[1909] = [ 155, 4, 2055, 4, 27 ];
LunarMonths[1910] = [ 155, 5, 2055, 5, 26 ];
LunarMonths[1911] = [ 155, 6, 2055, 6, 25 ];
LunarMonths[1912] = [ 155, 0, 2055, 7, 24 ];
LunarMonths[1913] = [ 155, 7, 2055, 8, 23 ];
LunarMonths[1914] = [ 155, 8, 2055, 9, 21 ];
LunarMonths[1915] = [ 155, 9, 2055, 10, 20 ];
LunarMonths[1916] = [ 155, 10, 2055, 11, 19 ];
LunarMonths[1917] = [ 155, 11, 2055, 12, 18 ];
LunarMonths[1918] = [ 155, 12, 2056, 1, 17 ];
LunarMonths[1919] = [ 156, 1, 2056, 2, 15 ];
LunarMonths[1920] = [ 156, 2, 2056, 3, 16 ];
LunarMonths[1921] = [ 156, 3, 2056, 4, 15 ];
LunarMonths[1922] = [ 156, 4, 2056, 5, 15 ];
LunarMonths[1923] = [ 156, 5, 2056, 6, 13 ];
LunarMonths[1924] = [ 156, 6, 2056, 7, 13 ];
LunarMonths[1925] = [ 156, 7, 2056, 8, 11 ];
LunarMonths[1926] = [ 156, 8, 2056, 9, 10 ];
LunarMonths[1927] = [ 156, 9, 2056, 10, 9 ];
LunarMonths[1928] = [ 156, 10, 2056, 11, 7 ];
LunarMonths[1929] = [ 156, 11, 2056, 12, 7 ];
LunarMonths[1930] = [ 156, 12, 2057, 1, 5 ];
LunarMonths[1931] = [ 157, 1, 2057, 2, 4 ];
LunarMonths[1932] = [ 157, 2, 2057, 3, 5 ];
LunarMonths[1933] = [ 157, 3, 2057, 4, 4 ];
LunarMonths[1934] = [ 157, 4, 2057, 5, 4 ];
LunarMonths[1935] = [ 157, 5, 2057, 6, 2 ];
LunarMonths[1936] = [ 157, 6, 2057, 7, 2 ];
LunarMonths[1937] = [ 157, 7, 2057, 7, 31 ];
LunarMonths[1938] = [ 157, 8, 2057, 8, 30 ];
LunarMonths[1939] = [ 157, 9, 2057, 9, 29 ];
LunarMonths[1940] = [ 157, 10, 2057, 10, 28 ];
LunarMonths[1941] = [ 157, 11, 2057, 11, 26 ];
LunarMonths[1942] = [ 157, 12, 2057, 12, 26 ];
LunarMonths[1943] = [ 158, 1, 2058, 1, 24 ];
LunarMonths[1944] = [ 158, 2, 2058, 2, 23 ];
LunarMonths[1945] = [ 158, 3, 2058, 3, 24 ];
LunarMonths[1946] = [ 158, 4, 2058, 4, 23 ];
LunarMonths[1947] = [ 158, 0, 2058, 5, 22 ];
LunarMonths[1948] = [ 158, 5, 2058, 6, 21 ];
LunarMonths[1949] = [ 158, 6, 2058, 7, 20 ];
LunarMonths[1950] = [ 158, 7, 2058, 8, 19 ];
LunarMonths[1951] = [ 158, 8, 2058, 9, 18 ];
LunarMonths[1952] = [ 158, 9, 2058, 10, 17 ];
LunarMonths[1953] = [ 158, 10, 2058, 11, 16 ];
LunarMonths[1954] = [ 158, 11, 2058, 12, 16 ];
LunarMonths[1955] = [ 158, 12, 2059, 1, 14 ];
LunarMonths[1956] = [ 159, 1, 2059, 2, 12 ];
LunarMonths[1957] = [ 159, 2, 2059, 3, 14 ];
LunarMonths[1958] = [ 159, 3, 2059, 4, 12 ];
LunarMonths[1959] = [ 159, 4, 2059, 5, 12 ];
LunarMonths[1960] = [ 159, 5, 2059, 6, 10 ];
LunarMonths[1961] = [ 159, 6, 2059, 7, 10 ];
LunarMonths[1962] = [ 159, 7, 2059, 8, 8 ];
LunarMonths[1963] = [ 159, 8, 2059, 9, 7 ];
LunarMonths[1964] = [ 159, 9, 2059, 10, 6 ];
LunarMonths[1965] = [ 159, 10, 2059, 11, 5 ];
LunarMonths[1966] = [ 159, 11, 2059, 12, 5 ];
LunarMonths[1967] = [ 159, 12, 2060, 1, 4 ];
LunarMonths[1968] = [ 160, 1, 2060, 2, 2 ];
LunarMonths[1969] = [ 160, 2, 2060, 3, 3 ];
LunarMonths[1970] = [ 160, 3, 2060, 4, 1 ];
LunarMonths[1971] = [ 160, 4, 2060, 4, 30 ];
LunarMonths[1972] = [ 160, 5, 2060, 5, 30 ];
LunarMonths[1973] = [ 160, 6, 2060, 6, 28 ];
LunarMonths[1974] = [ 160, 7, 2060, 7, 27 ];
LunarMonths[1975] = [ 160, 8, 2060, 8, 26 ];
LunarMonths[1976] = [ 160, 9, 2060, 9, 24 ];
LunarMonths[1977] = [ 160, 10, 2060, 10, 24 ];
LunarMonths[1978] = [ 160, 11, 2060, 11, 23 ];
LunarMonths[1979] = [ 160, 12, 2060, 12, 23 ];
LunarMonths[1980] = [ 161, 1, 2061, 1, 21 ];
LunarMonths[1981] = [ 161, 2, 2061, 2, 20 ];
LunarMonths[1982] = [ 161, 3, 2061, 3, 22 ];
LunarMonths[1983] = [ 161, 0, 2061, 4, 20 ];
LunarMonths[1984] = [ 161, 4, 2061, 5, 19 ];
LunarMonths[1985] = [ 161, 5, 2061, 6, 18 ];
LunarMonths[1986] = [ 161, 6, 2061, 7, 17 ];
LunarMonths[1987] = [ 161, 7, 2061, 8, 15 ];
LunarMonths[1988] = [ 161, 8, 2061, 9, 14 ];
LunarMonths[1989] = [ 161, 9, 2061, 10, 13 ];
LunarMonths[1990] = [ 161, 10, 2061, 11, 12 ];
LunarMonths[1991] = [ 161, 11, 2061, 12, 12 ];
LunarMonths[1992] = [ 161, 12, 2062, 1, 11 ];
LunarMonths[1993] = [ 162, 1, 2062, 2, 9 ];
LunarMonths[1994] = [ 162, 2, 2062, 3, 11 ];
LunarMonths[1995] = [ 162, 3, 2062, 4, 10 ];
LunarMonths[1996] = [ 162, 4, 2062, 5, 9 ];
LunarMonths[1997] = [ 162, 5, 2062, 6, 7 ];
LunarMonths[1998] = [ 162, 6, 2062, 7, 7 ];
LunarMonths[1999] = [ 162, 7, 2062, 8, 5 ];
LunarMonths[2000] = [ 162, 8, 2062, 9, 3 ];
LunarMonths[2001] = [ 162, 9, 2062, 10, 3 ];
LunarMonths[2002] = [ 162, 10, 2062, 11, 1 ];
LunarMonths[2003] = [ 162, 11, 2062, 12, 1 ];
LunarMonths[2004] = [ 162, 12, 2062, 12, 31 ];
LunarMonths[2005] = [ 163, 1, 2063, 1, 29 ];
LunarMonths[2006] = [ 163, 2, 2063, 2, 28 ];
LunarMonths[2007] = [ 163, 3, 2063, 3, 30 ];
LunarMonths[2008] = [ 163, 4, 2063, 4, 28 ];
LunarMonths[2009] = [ 163, 5, 2063, 5, 28 ];
LunarMonths[2010] = [ 163, 6, 2063, 6, 26 ];
LunarMonths[2011] = [ 163, 7, 2063, 7, 26 ];
LunarMonths[2012] = [ 163, 0, 2063, 8, 24 ];
LunarMonths[2013] = [ 163, 8, 2063, 9, 22 ];
LunarMonths[2014] = [ 163, 9, 2063, 10, 22 ];
LunarMonths[2015] = [ 163, 10, 2063, 11, 20 ];
LunarMonths[2016] = [ 163, 11, 2063, 12, 20 ];
LunarMonths[2017] = [ 163, 12, 2064, 1, 18 ];
LunarMonths[2018] = [ 164, 1, 2064, 2, 17 ];
LunarMonths[2019] = [ 164, 2, 2064, 3, 18 ];
LunarMonths[2020] = [ 164, 3, 2064, 4, 17 ];
LunarMonths[2021] = [ 164, 4, 2064, 5, 16 ];
LunarMonths[2022] = [ 164, 5, 2064, 6, 15 ];
LunarMonths[2023] = [ 164, 6, 2064, 7, 14 ];
LunarMonths[2024] = [ 164, 7, 2064, 8, 13 ];
LunarMonths[2025] = [ 164, 8, 2064, 9, 11 ];
LunarMonths[2026] = [ 164, 9, 2064, 10, 10 ];
LunarMonths[2027] = [ 164, 10, 2064, 11, 9 ];
LunarMonths[2028] = [ 164, 11, 2064, 12, 8 ];
LunarMonths[2029] = [ 164, 12, 2065, 1, 7 ];
LunarMonths[2030] = [ 165, 1, 2065, 2, 5 ];
LunarMonths[2031] = [ 165, 2, 2065, 3, 7 ];
LunarMonths[2032] = [ 165, 3, 2065, 4, 6 ];
LunarMonths[2033] = [ 165, 4, 2065, 5, 5 ];
LunarMonths[2034] = [ 165, 5, 2065, 6, 4 ];
LunarMonths[2035] = [ 165, 6, 2065, 7, 4 ];
LunarMonths[2036] = [ 165, 7, 2065, 8, 2 ];
LunarMonths[2037] = [ 165, 8, 2065, 9, 1 ];
LunarMonths[2038] = [ 165, 9, 2065, 9, 30 ];
LunarMonths[2039] = [ 165, 10, 2065, 10, 29 ];
LunarMonths[2040] = [ 165, 11, 2065, 11, 28 ];
LunarMonths[2041] = [ 165, 12, 2065, 12, 27 ];
LunarMonths[2042] = [ 166, 1, 2066, 1, 26 ];
LunarMonths[2043] = [ 166, 2, 2066, 2, 24 ];
LunarMonths[2044] = [ 166, 3, 2066, 3, 26 ];
LunarMonths[2045] = [ 166, 4, 2066, 4, 24 ];
LunarMonths[2046] = [ 166, 5, 2066, 5, 24 ];
LunarMonths[2047] = [ 166, 0, 2066, 6, 23 ];
LunarMonths[2048] = [ 166, 6, 2066, 7, 22 ];
LunarMonths[2049] = [ 166, 7, 2066, 8, 21 ];
LunarMonths[2050] = [ 166, 8, 2066, 9, 19 ];
LunarMonths[2051] = [ 166, 9, 2066, 10, 19 ];
LunarMonths[2052] = [ 166, 10, 2066, 11, 17 ];
LunarMonths[2053] = [ 166, 11, 2066, 12, 17 ];
LunarMonths[2054] = [ 166, 12, 2067, 1, 15 ];
LunarMonths[2055] = [ 167, 1, 2067, 2, 14 ];
LunarMonths[2056] = [ 167, 2, 2067, 3, 15 ];
LunarMonths[2057] = [ 167, 3, 2067, 4, 14 ];
LunarMonths[2058] = [ 167, 4, 2067, 5, 13 ];
LunarMonths[2059] = [ 167, 5, 2067, 6, 12 ];
LunarMonths[2060] = [ 167, 6, 2067, 7, 11 ];
LunarMonths[2061] = [ 167, 7, 2067, 8, 10 ];
LunarMonths[2062] = [ 167, 8, 2067, 9, 9 ];
LunarMonths[2063] = [ 167, 9, 2067, 10, 8 ];
LunarMonths[2064] = [ 167, 10, 2067, 11, 7 ];
LunarMonths[2065] = [ 167, 11, 2067, 12, 6 ];
LunarMonths[2066] = [ 167, 12, 2068, 1, 5 ];
LunarMonths[2067] = [ 168, 1, 2068, 2, 3 ];
LunarMonths[2068] = [ 168, 2, 2068, 3, 4 ];
LunarMonths[2069] = [ 168, 3, 2068, 4, 2 ];
LunarMonths[2070] = [ 168, 4, 2068, 5, 2 ];
LunarMonths[2071] = [ 168, 5, 2068, 5, 31 ];
LunarMonths[2072] = [ 168, 6, 2068, 6, 29 ];
LunarMonths[2073] = [ 168, 7, 2068, 7, 29 ];
LunarMonths[2074] = [ 168, 8, 2068, 8, 28 ];
LunarMonths[2075] = [ 168, 9, 2068, 9, 26 ];
LunarMonths[2076] = [ 168, 10, 2068, 10, 26 ];
LunarMonths[2077] = [ 168, 11, 2068, 11, 25 ];
LunarMonths[2078] = [ 168, 12, 2068, 12, 24 ];
LunarMonths[2079] = [ 169, 1, 2069, 1, 23 ];
LunarMonths[2080] = [ 169, 2, 2069, 2, 21 ];
LunarMonths[2081] = [ 169, 3, 2069, 3, 23 ];
LunarMonths[2082] = [ 169, 4, 2069, 4, 21 ];
LunarMonths[2083] = [ 169, 0, 2069, 5, 21 ];
LunarMonths[2084] = [ 169, 5, 2069, 6, 19 ];
LunarMonths[2085] = [ 169, 6, 2069, 7, 18 ];
LunarMonths[2086] = [ 169, 7, 2069, 8, 17 ];
LunarMonths[2087] = [ 169, 8, 2069, 9, 15 ];
LunarMonths[2088] = [ 169, 9, 2069, 10, 15 ];
LunarMonths[2089] = [ 169, 10, 2069, 11, 14 ];
LunarMonths[2090] = [ 169, 11, 2069, 12, 14 ];
LunarMonths[2091] = [ 169, 12, 2070, 1, 12 ];
LunarMonths[2092] = [ 170, 1, 2070, 2, 11 ];
LunarMonths[2093] = [ 170, 2, 2070, 3, 12 ];
LunarMonths[2094] = [ 170, 3, 2070, 4, 11 ];
LunarMonths[2095] = [ 170, 4, 2070, 5, 10 ];
LunarMonths[2096] = [ 170, 5, 2070, 6, 9 ];
LunarMonths[2097] = [ 170, 6, 2070, 7, 8 ];
LunarMonths[2098] = [ 170, 7, 2070, 8, 6 ];
LunarMonths[2099] = [ 170, 8, 2070, 9, 5 ];
LunarMonths[2100] = [ 170, 9, 2070, 10, 4 ];
LunarMonths[2101] = [ 170, 10, 2070, 11, 3 ];
LunarMonths[2102] = [ 170, 11, 2070, 12, 3 ];
LunarMonths[2103] = [ 170, 12, 2071, 1, 1 ];
LunarMonths[2104] = [ 171, 1, 2071, 1, 31 ];
LunarMonths[2105] = [ 171, 2, 2071, 3, 2 ];
LunarMonths[2106] = [ 171, 3, 2071, 3, 31 ];
LunarMonths[2107] = [ 171, 4, 2071, 4, 30 ];
LunarMonths[2108] = [ 171, 5, 2071, 5, 29 ];
LunarMonths[2109] = [ 171, 6, 2071, 6, 28 ];
LunarMonths[2110] = [ 171, 7, 2071, 7, 27 ];
LunarMonths[2111] = [ 171, 8, 2071, 8, 25 ];
LunarMonths[2112] = [ 171, 0, 2071, 9, 24 ];
LunarMonths[2113] = [ 171, 9, 2071, 10, 23 ];
LunarMonths[2114] = [ 171, 10, 2071, 11, 22 ];
LunarMonths[2115] = [ 171, 11, 2071, 12, 21 ];
LunarMonths[2116] = [ 171, 12, 2072, 1, 20 ];
LunarMonths[2117] = [ 172, 1, 2072, 2, 19 ];
LunarMonths[2118] = [ 172, 2, 2072, 3, 20 ];
LunarMonths[2119] = [ 172, 3, 2072, 4, 18 ];
LunarMonths[2120] = [ 172, 4, 2072, 5, 18 ];
LunarMonths[2121] = [ 172, 5, 2072, 6, 16 ];
LunarMonths[2122] = [ 172, 6, 2072, 7, 16 ];
LunarMonths[2123] = [ 172, 7, 2072, 8, 14 ];
LunarMonths[2124] = [ 172, 8, 2072, 9, 12 ];
LunarMonths[2125] = [ 172, 9, 2072, 10, 12 ];
LunarMonths[2126] = [ 172, 10, 2072, 11, 10 ];
LunarMonths[2127] = [ 172, 11, 2072, 12, 10 ];
LunarMonths[2128] = [ 172, 12, 2073, 1, 8 ];
LunarMonths[2129] = [ 173, 1, 2073, 2, 7 ];
LunarMonths[2130] = [ 173, 2, 2073, 3, 9 ];
LunarMonths[2131] = [ 173, 3, 2073, 4, 7 ];
LunarMonths[2132] = [ 173, 4, 2073, 5, 7 ];
LunarMonths[2133] = [ 173, 5, 2073, 6, 6 ];
LunarMonths[2134] = [ 173, 6, 2073, 7, 5 ];
LunarMonths[2135] = [ 173, 7, 2073, 8, 4 ];
LunarMonths[2136] = [ 173, 8, 2073, 9, 2 ];
LunarMonths[2137] = [ 173, 9, 2073, 10, 1 ];
LunarMonths[2138] = [ 173, 10, 2073, 10, 31 ];
LunarMonths[2139] = [ 173, 11, 2073, 11, 29 ];
LunarMonths[2140] = [ 173, 12, 2073, 12, 29 ];
LunarMonths[2141] = [ 174, 1, 2074, 1, 27 ];
LunarMonths[2142] = [ 174, 2, 2074, 2, 26 ];
LunarMonths[2143] = [ 174, 3, 2074, 3, 27 ];
LunarMonths[2144] = [ 174, 4, 2074, 4, 26 ];
LunarMonths[2145] = [ 174, 5, 2074, 5, 26 ];
LunarMonths[2146] = [ 174, 6, 2074, 6, 24 ];
LunarMonths[2147] = [ 174, 0, 2074, 7, 24 ];
LunarMonths[2148] = [ 174, 7, 2074, 8, 22 ];
LunarMonths[2149] = [ 174, 8, 2074, 9, 21 ];
LunarMonths[2150] = [ 174, 9, 2074, 10, 20 ];
LunarMonths[2151] = [ 174, 10, 2074, 11, 19 ];
LunarMonths[2152] = [ 174, 11, 2074, 12, 18 ];
LunarMonths[2153] = [ 174, 12, 2075, 1, 17 ];
LunarMonths[2154] = [ 175, 1, 2075, 2, 15 ];
LunarMonths[2155] = [ 175, 2, 2075, 3, 17 ];
LunarMonths[2156] = [ 175, 3, 2075, 4, 15 ];
LunarMonths[2157] = [ 175, 4, 2075, 5, 15 ];
LunarMonths[2158] = [ 175, 5, 2075, 6, 13 ];
LunarMonths[2159] = [ 175, 6, 2075, 7, 13 ];
LunarMonths[2160] = [ 175, 7, 2075, 8, 12 ];
LunarMonths[2161] = [ 175, 8, 2075, 9, 10 ];
LunarMonths[2162] = [ 175, 9, 2075, 10, 10 ];
LunarMonths[2163] = [ 175, 10, 2075, 11, 8 ];
LunarMonths[2164] = [ 175, 11, 2075, 12, 8 ];
LunarMonths[2165] = [ 175, 12, 2076, 1, 6 ];
LunarMonths[2166] = [ 176, 1, 2076, 2, 5 ];
LunarMonths[2167] = [ 176, 2, 2076, 3, 5 ];
LunarMonths[2168] = [ 176, 3, 2076, 4, 4 ];
LunarMonths[2169] = [ 176, 4, 2076, 5, 3 ];
LunarMonths[2170] = [ 176, 5, 2076, 6, 2 ];
LunarMonths[2171] = [ 176, 6, 2076, 7, 1 ];
LunarMonths[2172] = [ 176, 7, 2076, 7, 31 ];
LunarMonths[2173] = [ 176, 8, 2076, 8, 29 ];
LunarMonths[2174] = [ 176, 9, 2076, 9, 28 ];
LunarMonths[2175] = [ 176, 10, 2076, 10, 28 ];
LunarMonths[2176] = [ 176, 11, 2076, 11, 26 ];
LunarMonths[2177] = [ 176, 12, 2076, 12, 26 ];
LunarMonths[2178] = [ 177, 1, 2077, 1, 24 ];
LunarMonths[2179] = [ 177, 2, 2077, 2, 23 ];
LunarMonths[2180] = [ 177, 3, 2077, 3, 24 ];
LunarMonths[2181] = [ 177, 4, 2077, 4, 23 ];
LunarMonths[2182] = [ 177, 0, 2077, 5, 22 ];
LunarMonths[2183] = [ 177, 5, 2077, 6, 20 ];
LunarMonths[2184] = [ 177, 6, 2077, 7, 20 ];
LunarMonths[2185] = [ 177, 7, 2077, 8, 18 ];
LunarMonths[2186] = [ 177, 8, 2077, 9, 17 ];
LunarMonths[2187] = [ 177, 9, 2077, 10, 17 ];
LunarMonths[2188] = [ 177, 10, 2077, 11, 16 ];
LunarMonths[2189] = [ 177, 11, 2077, 12, 15 ];
LunarMonths[2190] = [ 177, 12, 2078, 1, 14 ];
LunarMonths[2191] = [ 178, 1, 2078, 2, 12 ];
LunarMonths[2192] = [ 178, 2, 2078, 3, 14 ];
LunarMonths[2193] = [ 178, 3, 2078, 4, 12 ];
LunarMonths[2194] = [ 178, 4, 2078, 5, 12 ];
LunarMonths[2195] = [ 178, 5, 2078, 6, 10 ];
LunarMonths[2196] = [ 178, 6, 2078, 7, 9 ];
LunarMonths[2197] = [ 178, 7, 2078, 8, 8 ];
LunarMonths[2198] = [ 178, 8, 2078, 9, 6 ];
LunarMonths[2199] = [ 178, 9, 2078, 10, 6 ];
LunarMonths[2200] = [ 178, 10, 2078, 11, 5 ];
LunarMonths[2201] = [ 178, 11, 2078, 12, 4 ];
LunarMonths[2202] = [ 178, 12, 2079, 1, 3 ];
LunarMonths[2203] = [ 179, 1, 2079, 2, 2 ];
LunarMonths[2204] = [ 179, 2, 2079, 3, 3 ];
LunarMonths[2205] = [ 179, 3, 2079, 4, 2 ];
LunarMonths[2206] = [ 179, 4, 2079, 5, 1 ];
LunarMonths[2207] = [ 179, 5, 2079, 5, 31 ];
LunarMonths[2208] = [ 179, 6, 2079, 6, 29 ];
LunarMonths[2209] = [ 179, 7, 2079, 7, 28 ];
LunarMonths[2210] = [ 179, 8, 2079, 8, 27 ];
LunarMonths[2211] = [ 179, 9, 2079, 9, 25 ];
LunarMonths[2212] = [ 179, 10, 2079, 10, 25 ];
LunarMonths[2213] = [ 179, 11, 2079, 11, 23 ];
LunarMonths[2214] = [ 179, 12, 2079, 12, 23 ];
LunarMonths[2215] = [ 180, 1, 2080, 1, 22 ];
LunarMonths[2216] = [ 180, 2, 2080, 2, 21 ];
LunarMonths[2217] = [ 180, 3, 2080, 3, 21 ];
LunarMonths[2218] = [ 180, 0, 2080, 4, 20 ];
LunarMonths[2219] = [ 180, 4, 2080, 5, 19 ];
LunarMonths[2220] = [ 180, 5, 2080, 6, 18 ];
LunarMonths[2221] = [ 180, 6, 2080, 7, 17 ];
LunarMonths[2222] = [ 180, 7, 2080, 8, 15 ];
LunarMonths[2223] = [ 180, 8, 2080, 9, 14 ];
LunarMonths[2224] = [ 180, 9, 2080, 10, 13 ];
LunarMonths[2225] = [ 180, 10, 2080, 11, 11 ];
LunarMonths[2226] = [ 180, 11, 2080, 12, 11 ];
LunarMonths[2227] = [ 180, 12, 2081, 1, 10 ];
LunarMonths[2228] = [ 181, 1, 2081, 2, 9 ];
LunarMonths[2229] = [ 181, 2, 2081, 3, 10 ];
LunarMonths[2230] = [ 181, 3, 2081, 4, 9 ];
LunarMonths[2231] = [ 181, 4, 2081, 5, 9 ];
LunarMonths[2232] = [ 181, 5, 2081, 6, 7 ];
LunarMonths[2233] = [ 181, 6, 2081, 7, 7 ];
LunarMonths[2234] = [ 181, 7, 2081, 8, 5 ];
LunarMonths[2235] = [ 181, 8, 2081, 9, 3 ];
LunarMonths[2236] = [ 181, 9, 2081, 10, 3 ];
LunarMonths[2237] = [ 181, 10, 2081, 11, 1 ];
LunarMonths[2238] = [ 181, 11, 2081, 11, 30 ];
LunarMonths[2239] = [ 181, 12, 2081, 12, 30 ];
LunarMonths[2240] = [ 182, 1, 2082, 1, 29 ];
LunarMonths[2241] = [ 182, 2, 2082, 2, 27 ];
LunarMonths[2242] = [ 182, 3, 2082, 3, 29 ];
LunarMonths[2243] = [ 182, 4, 2082, 4, 28 ];
LunarMonths[2244] = [ 182, 5, 2082, 5, 28 ];
LunarMonths[2245] = [ 182, 6, 2082, 6, 26 ];
LunarMonths[2246] = [ 182, 7, 2082, 7, 25 ];
LunarMonths[2247] = [ 182, 0, 2082, 8, 24 ];
LunarMonths[2248] = [ 182, 8, 2082, 9, 22 ];
LunarMonths[2249] = [ 182, 9, 2082, 10, 22 ];
LunarMonths[2250] = [ 182, 10, 2082, 11, 20 ];
LunarMonths[2251] = [ 182, 11, 2082, 12, 19 ];
LunarMonths[2252] = [ 182, 12, 2083, 1, 18 ];
LunarMonths[2253] = [ 183, 1, 2083, 2, 17 ];
LunarMonths[2254] = [ 183, 2, 2083, 3, 18 ];
LunarMonths[2255] = [ 183, 3, 2083, 4, 17 ];
LunarMonths[2256] = [ 183, 4, 2083, 5, 17 ];
LunarMonths[2257] = [ 183, 5, 2083, 6, 15 ];
LunarMonths[2258] = [ 183, 6, 2083, 7, 15 ];
LunarMonths[2259] = [ 183, 7, 2083, 8, 13 ];
LunarMonths[2260] = [ 183, 8, 2083, 9, 12 ];
LunarMonths[2261] = [ 183, 9, 2083, 10, 11 ];
LunarMonths[2262] = [ 183, 10, 2083, 11, 10 ];
LunarMonths[2263] = [ 183, 11, 2083, 12, 9 ];
LunarMonths[2264] = [ 183, 12, 2084, 1, 8 ];
LunarMonths[2265] = [ 184, 1, 2084, 2, 6 ];
LunarMonths[2266] = [ 184, 2, 2084, 3, 7 ];
LunarMonths[2267] = [ 184, 3, 2084, 4, 5 ];
LunarMonths[2268] = [ 184, 4, 2084, 5, 5 ];
LunarMonths[2269] = [ 184, 5, 2084, 6, 3 ];
LunarMonths[2270] = [ 184, 6, 2084, 7, 3 ];
LunarMonths[2271] = [ 184, 7, 2084, 8, 2 ];
LunarMonths[2272] = [ 184, 8, 2084, 8, 31 ];
LunarMonths[2273] = [ 184, 9, 2084, 9, 30 ];
LunarMonths[2274] = [ 184, 10, 2084, 10, 29 ];
LunarMonths[2275] = [ 184, 11, 2084, 11, 28 ];
LunarMonths[2276] = [ 184, 12, 2084, 12, 27 ];
LunarMonths[2277] = [ 185, 1, 2085, 1, 26 ];
LunarMonths[2278] = [ 185, 2, 2085, 2, 24 ];
LunarMonths[2279] = [ 185, 3, 2085, 3, 26 ];
LunarMonths[2280] = [ 185, 4, 2085, 4, 24 ];
LunarMonths[2281] = [ 185, 5, 2085, 5, 23 ];
LunarMonths[2282] = [ 185, 0, 2085, 6, 22 ];
LunarMonths[2283] = [ 185, 6, 2085, 7, 22 ];
LunarMonths[2284] = [ 185, 7, 2085, 8, 20 ];
LunarMonths[2285] = [ 185, 8, 2085, 9, 19 ];
LunarMonths[2286] = [ 185, 9, 2085, 10, 19 ];
LunarMonths[2287] = [ 185, 10, 2085, 11, 17 ];
LunarMonths[2288] = [ 185, 11, 2085, 12, 17 ];
LunarMonths[2289] = [ 185, 12, 2086, 1, 15 ];
LunarMonths[2290] = [ 186, 1, 2086, 2, 14 ];
LunarMonths[2291] = [ 186, 2, 2086, 3, 15 ];
LunarMonths[2292] = [ 186, 3, 2086, 4, 14 ];
LunarMonths[2293] = [ 186, 4, 2086, 5, 13 ];
LunarMonths[2294] = [ 186, 5, 2086, 6, 11 ];
LunarMonths[2295] = [ 186, 6, 2086, 7, 11 ];
LunarMonths[2296] = [ 186, 7, 2086, 8, 9 ];
LunarMonths[2297] = [ 186, 8, 2086, 9, 8 ];
LunarMonths[2298] = [ 186, 9, 2086, 10, 8 ];
LunarMonths[2299] = [ 186, 10, 2086, 11, 6 ];
LunarMonths[2300] = [ 186, 11, 2086, 12, 6 ];
LunarMonths[2301] = [ 186, 12, 2087, 1, 5 ];
LunarMonths[2302] = [ 187, 1, 2087, 2, 3 ];
LunarMonths[2303] = [ 187, 2, 2087, 3, 5 ];
LunarMonths[2304] = [ 187, 3, 2087, 4, 3 ];
LunarMonths[2305] = [ 187, 4, 2087, 5, 3 ];
LunarMonths[2306] = [ 187, 5, 2087, 6, 1 ];
LunarMonths[2307] = [ 187, 6, 2087, 6, 30 ];
LunarMonths[2308] = [ 187, 7, 2087, 7, 30 ];
LunarMonths[2309] = [ 187, 8, 2087, 8, 28 ];
LunarMonths[2310] = [ 187, 9, 2087, 9, 27 ];
LunarMonths[2311] = [ 187, 10, 2087, 10, 26 ];
LunarMonths[2312] = [ 187, 11, 2087, 11, 25 ];
LunarMonths[2313] = [ 187, 12, 2087, 12, 25 ];
LunarMonths[2314] = [ 188, 1, 2088, 1, 24 ];
LunarMonths[2315] = [ 188, 2, 2088, 2, 22 ];
LunarMonths[2316] = [ 188, 3, 2088, 3, 23 ];
LunarMonths[2317] = [ 188, 4, 2088, 4, 21 ];
LunarMonths[2318] = [ 188, 0, 2088, 5, 21 ];
LunarMonths[2319] = [ 188, 5, 2088, 6, 19 ];
LunarMonths[2320] = [ 188, 6, 2088, 7, 18 ];
LunarMonths[2321] = [ 188, 7, 2088, 8, 17 ];
LunarMonths[2322] = [ 188, 8, 2088, 9, 15 ];
LunarMonths[2323] = [ 188, 9, 2088, 10, 14 ];
LunarMonths[2324] = [ 188, 10, 2088, 11, 13 ];
LunarMonths[2325] = [ 188, 11, 2088, 12, 13 ];
LunarMonths[2326] = [ 188, 12, 2089, 1, 12 ];
LunarMonths[2327] = [ 189, 1, 2089, 2, 10 ];
LunarMonths[2328] = [ 189, 2, 2089, 3, 12 ];
LunarMonths[2329] = [ 189, 3, 2089, 4, 11 ];
LunarMonths[2330] = [ 189, 4, 2089, 5, 10 ];
LunarMonths[2331] = [ 189, 5, 2089, 6, 9 ];
LunarMonths[2332] = [ 189, 6, 2089, 7, 8 ];
LunarMonths[2333] = [ 189, 7, 2089, 8, 6 ];
LunarMonths[2334] = [ 189, 8, 2089, 9, 5 ];
LunarMonths[2335] = [ 189, 9, 2089, 10, 4 ];
LunarMonths[2336] = [ 189, 10, 2089, 11, 2 ];
LunarMonths[2337] = [ 189, 11, 2089, 12, 2 ];
LunarMonths[2338] = [ 189, 12, 2090, 1, 1 ];
LunarMonths[2339] = [ 190, 1, 2090, 1, 30 ];
LunarMonths[2340] = [ 190, 2, 2090, 3, 1 ];
LunarMonths[2341] = [ 190, 3, 2090, 3, 31 ];
LunarMonths[2342] = [ 190, 4, 2090, 4, 30 ];
LunarMonths[2343] = [ 190, 5, 2090, 5, 29 ];
LunarMonths[2344] = [ 190, 6, 2090, 6, 28 ];
LunarMonths[2345] = [ 190, 7, 2090, 7, 27 ];
LunarMonths[2346] = [ 190, 8, 2090, 8, 25 ];
LunarMonths[2347] = [ 190, 0, 2090, 9, 24 ];
LunarMonths[2348] = [ 190, 9, 2090, 10, 23 ];
LunarMonths[2349] = [ 190, 10, 2090, 11, 21 ];
LunarMonths[2350] = [ 190, 11, 2090, 12, 21 ];
LunarMonths[2351] = [ 190, 12, 2091, 1, 20 ];
LunarMonths[2352] = [ 191, 1, 2091, 2, 18 ];
LunarMonths[2353] = [ 191, 2, 2091, 3, 20 ];
LunarMonths[2354] = [ 191, 3, 2091, 4, 19 ];
LunarMonths[2355] = [ 191, 4, 2091, 5, 18 ];
LunarMonths[2356] = [ 191, 5, 2091, 6, 17 ];
LunarMonths[2357] = [ 191, 6, 2091, 7, 16 ];
LunarMonths[2358] = [ 191, 7, 2091, 8, 15 ];
LunarMonths[2359] = [ 191, 8, 2091, 9, 13 ];
LunarMonths[2360] = [ 191, 9, 2091, 10, 13 ];
LunarMonths[2361] = [ 191, 10, 2091, 11, 11 ];
LunarMonths[2362] = [ 191, 11, 2091, 12, 10 ];
LunarMonths[2363] = [ 191, 12, 2092, 1, 9 ];
LunarMonths[2364] = [ 192, 1, 2092, 2, 7 ];
LunarMonths[2365] = [ 192, 2, 2092, 3, 8 ];
LunarMonths[2366] = [ 192, 3, 2092, 4, 7 ];
LunarMonths[2367] = [ 192, 4, 2092, 5, 6 ];
LunarMonths[2368] = [ 192, 5, 2092, 6, 5 ];
LunarMonths[2369] = [ 192, 6, 2092, 7, 5 ];
LunarMonths[2370] = [ 192, 7, 2092, 8, 3 ];
LunarMonths[2371] = [ 192, 8, 2092, 9, 2 ];
LunarMonths[2372] = [ 192, 9, 2092, 10, 1 ];
LunarMonths[2373] = [ 192, 10, 2092, 10, 31 ];
LunarMonths[2374] = [ 192, 11, 2092, 11, 29 ];
LunarMonths[2375] = [ 192, 12, 2092, 12, 29 ];
LunarMonths[2376] = [ 193, 1, 2093, 1, 27 ];
LunarMonths[2377] = [ 193, 2, 2093, 2, 25 ];
LunarMonths[2378] = [ 193, 3, 2093, 3, 27 ];
LunarMonths[2379] = [ 193, 4, 2093, 4, 26 ];
LunarMonths[2380] = [ 193, 5, 2093, 5, 25 ];
LunarMonths[2381] = [ 193, 6, 2093, 6, 24 ];
LunarMonths[2382] = [ 193, 0, 2093, 7, 23 ];
LunarMonths[2383] = [ 193, 7, 2093, 8, 22 ];
LunarMonths[2384] = [ 193, 8, 2093, 9, 21 ];
LunarMonths[2385] = [ 193, 9, 2093, 10, 20 ];
LunarMonths[2386] = [ 193, 10, 2093, 11, 19 ];
LunarMonths[2387] = [ 193, 11, 2093, 12, 18 ];
LunarMonths[2388] = [ 193, 12, 2094, 1, 17 ];
LunarMonths[2389] = [ 194, 1, 2094, 2, 15 ];
LunarMonths[2390] = [ 194, 2, 2094, 3, 16 ];
LunarMonths[2391] = [ 194, 3, 2094, 4, 15 ];
LunarMonths[2392] = [ 194, 4, 2094, 5, 14 ];
LunarMonths[2393] = [ 194, 5, 2094, 6, 13 ];
LunarMonths[2394] = [ 194, 6, 2094, 7, 12 ];
LunarMonths[2395] = [ 194, 7, 2094, 8, 11 ];
LunarMonths[2396] = [ 194, 8, 2094, 9, 10 ];
LunarMonths[2397] = [ 194, 9, 2094, 10, 9 ];
LunarMonths[2398] = [ 194, 10, 2094, 11, 8 ];
LunarMonths[2399] = [ 194, 11, 2094, 12, 8 ];
LunarMonths[2400] = [ 194, 12, 2095, 1, 6 ];
LunarMonths[2401] = [ 195, 1, 2095, 2, 5 ];
LunarMonths[2402] = [ 195, 2, 2095, 3, 6 ];
LunarMonths[2403] = [ 195, 3, 2095, 4, 5 ];
LunarMonths[2404] = [ 195, 4, 2095, 5, 4 ];
LunarMonths[2405] = [ 195, 5, 2095, 6, 2 ];
LunarMonths[2406] = [ 195, 6, 2095, 7, 2 ];
LunarMonths[2407] = [ 195, 7, 2095, 7, 31 ];
LunarMonths[2408] = [ 195, 8, 2095, 8, 30 ];
LunarMonths[2409] = [ 195, 9, 2095, 9, 28 ];
LunarMonths[2410] = [ 195, 10, 2095, 10, 28 ];
LunarMonths[2411] = [ 195, 11, 2095, 11, 27 ];
LunarMonths[2412] = [ 195, 12, 2095, 12, 27 ];
LunarMonths[2413] = [ 196, 1, 2096, 1, 25 ];
LunarMonths[2414] = [ 196, 2, 2096, 2, 24 ];
LunarMonths[2415] = [ 196, 3, 2096, 3, 24 ];
LunarMonths[2416] = [ 196, 4, 2096, 4, 23 ];
LunarMonths[2417] = [ 196, 0, 2096, 5, 22 ];
LunarMonths[2418] = [ 196, 5, 2096, 6, 20 ];
LunarMonths[2419] = [ 196, 6, 2096, 7, 20 ];
LunarMonths[2420] = [ 196, 7, 2096, 8, 18 ];
LunarMonths[2421] = [ 196, 8, 2096, 9, 16 ];
LunarMonths[2422] = [ 196, 9, 2096, 10, 16 ];
LunarMonths[2423] = [ 196, 10, 2096, 11, 15 ];
LunarMonths[2424] = [ 196, 11, 2096, 12, 15 ];
LunarMonths[2425] = [ 196, 12, 2097, 1, 13 ];
LunarMonths[2426] = [ 197, 1, 2097, 2, 12 ];
LunarMonths[2427] = [ 197, 2, 2097, 3, 14 ];
LunarMonths[2428] = [ 197, 3, 2097, 4, 12 ];
LunarMonths[2429] = [ 197, 4, 2097, 5, 12 ];
LunarMonths[2430] = [ 197, 5, 2097, 6, 10 ];
LunarMonths[2431] = [ 197, 6, 2097, 7, 9 ];
LunarMonths[2432] = [ 197, 7, 2097, 8, 8 ];
LunarMonths[2433] = [ 197, 8, 2097, 9, 6 ];
LunarMonths[2434] = [ 197, 9, 2097, 10, 5 ];
LunarMonths[2435] = [ 197, 10, 2097, 11, 4 ];
LunarMonths[2436] = [ 197, 11, 2097, 12, 4 ];
LunarMonths[2437] = [ 197, 12, 2098, 1, 2 ];
LunarMonths[2438] = [ 198, 1, 2098, 2, 1 ];
LunarMonths[2439] = [ 198, 2, 2098, 3, 3 ];
LunarMonths[2440] = [ 198, 3, 2098, 4, 2 ];
LunarMonths[2441] = [ 198, 4, 2098, 5, 1 ];
LunarMonths[2442] = [ 198, 5, 2098, 5, 31 ];
LunarMonths[2443] = [ 198, 6, 2098, 6, 29 ];
LunarMonths[2444] = [ 198, 7, 2098, 7, 28 ];
LunarMonths[2445] = [ 198, 8, 2098, 8, 26 ];
LunarMonths[2446] = [ 198, 9, 2098, 9, 25 ];
LunarMonths[2447] = [ 198, 10, 2098, 10, 24 ];
LunarMonths[2448] = [ 198, 11, 2098, 11, 23 ];
LunarMonths[2449] = [ 198, 12, 2098, 12, 22 ];
LunarMonths[2450] = [ 199, 1, 2099, 1, 21 ];
LunarMonths[2451] = [ 199, 2, 2099, 2, 20 ];
LunarMonths[2452] = [ 199, 0, 2099, 3, 22 ];
LunarMonths[2453] = [ 199, 3, 2099, 4, 20 ];
LunarMonths[2454] = [ 199, 4, 2099, 5, 20 ];
LunarMonths[2455] = [ 199, 5, 2099, 6, 19 ];
LunarMonths[2456] = [ 199, 6, 2099, 7, 18 ];
LunarMonths[2457] = [ 199, 7, 2099, 8, 16 ];
LunarMonths[2458] = [ 199, 8, 2099, 9, 15 ];
LunarMonths[2459] = [ 199, 9, 2099, 10, 14 ];
LunarMonths[2460] = [ 199, 10, 2099, 11, 12 ];
LunarMonths[2461] = [ 199, 11, 2099, 12, 12 ];
LunarMonths[2462] = [ 199, 12, 2100, 1, 10 ];
LunarMonths[2463] = [ 200, 1, 2100, 2, 9 ];
LunarMonths[2464] = [ 200, 2, 2100, 3, 11 ];
LunarMonths[2465] = [ 200, 3, 2100, 4, 10 ];
LunarMonths[2466] = [ 200, 4, 2100, 5, 9 ];
LunarMonths[2467] = [ 200, 5, 2100, 6, 8 ];
LunarMonths[2468] = [ 200, 6, 2100, 7, 7 ];
LunarMonths[2469] = [ 200, 7, 2100, 8, 6 ];
LunarMonths[2470] = [ 200, 8, 2100, 9, 4 ];
LunarMonths[2471] = [ 200, 9, 2100, 10, 4 ];
LunarMonths[2472] = [ 200, 10, 2100, 11, 2 ];
LunarMonths[2473] = [ 200, 11, 2100, 12, 1 ];
LunarMonths[2474] = [ 200, 12, 2100, 12, 31 ];
LunarMonths[2475] = [ 201, 1, 2101, 1, 29 ];

// Array of indices into the LunarMonths array for quick access by Gregorian year
// The value is the LunarMonths index which includes 1st January for that year
var LunarMonthIndexForYear = new Array( TotalYears );
LunarMonthIndexForYear[0] = 0;	// 1901
LunarMonthIndexForYear[1] = 12;	// 1902
LunarMonthIndexForYear[2] = 25;	// 1903
LunarMonthIndexForYear[3] = 37;	// 1904
LunarMonthIndexForYear[4] = 49;	// 1905
LunarMonthIndexForYear[5] = 62;	// 1906
LunarMonthIndexForYear[6] = 74;	// 1907
LunarMonthIndexForYear[7] = 86;	// 1908
LunarMonthIndexForYear[8] = 99;	// 1909
LunarMonthIndexForYear[9] = 111;	// 1910
LunarMonthIndexForYear[10] = 124;	// 1911
LunarMonthIndexForYear[11] = 136;	// 1912
LunarMonthIndexForYear[12] = 148;	// 1913
LunarMonthIndexForYear[13] = 161;	// 1914
LunarMonthIndexForYear[14] = 173;	// 1915
LunarMonthIndexForYear[15] = 185;	// 1916
LunarMonthIndexForYear[16] = 198;	// 1917
LunarMonthIndexForYear[17] = 210;	// 1918
LunarMonthIndexForYear[18] = 222;	// 1919
LunarMonthIndexForYear[19] = 235;	// 1920
LunarMonthIndexForYear[20] = 247;	// 1921
LunarMonthIndexForYear[21] = 260;	// 1922
LunarMonthIndexForYear[22] = 272;	// 1923
LunarMonthIndexForYear[23] = 284;	// 1924
LunarMonthIndexForYear[24] = 297;	// 1925
LunarMonthIndexForYear[25] = 309;	// 1926
LunarMonthIndexForYear[26] = 321;	// 1927
LunarMonthIndexForYear[27] = 334;	// 1928
LunarMonthIndexForYear[28] = 346;	// 1929
LunarMonthIndexForYear[29] = 359;	// 1930
LunarMonthIndexForYear[30] = 371;	// 1931
LunarMonthIndexForYear[31] = 383;	// 1932
LunarMonthIndexForYear[32] = 396;	// 1933
LunarMonthIndexForYear[33] = 408;	// 1934
LunarMonthIndexForYear[34] = 420;	// 1935
LunarMonthIndexForYear[35] = 433;	// 1936
LunarMonthIndexForYear[36] = 445;	// 1937
LunarMonthIndexForYear[37] = 457;	// 1938
LunarMonthIndexForYear[38] = 470;	// 1939
LunarMonthIndexForYear[39] = 482;	// 1940
LunarMonthIndexForYear[40] = 495;	// 1941
LunarMonthIndexForYear[41] = 507;	// 1942
LunarMonthIndexForYear[42] = 519;	// 1943
LunarMonthIndexForYear[43] = 532;	// 1944
LunarMonthIndexForYear[44] = 544;	// 1945
LunarMonthIndexForYear[45] = 556;	// 1946
LunarMonthIndexForYear[46] = 569;	// 1947
LunarMonthIndexForYear[47] = 581;	// 1948
LunarMonthIndexForYear[48] = 594;	// 1949
LunarMonthIndexForYear[49] = 606;	// 1950
LunarMonthIndexForYear[50] = 618;	// 1951
LunarMonthIndexForYear[51] = 631;	// 1952
LunarMonthIndexForYear[52] = 643;	// 1953
LunarMonthIndexForYear[53] = 655;	// 1954
LunarMonthIndexForYear[54] = 668;	// 1955
LunarMonthIndexForYear[55] = 680;	// 1956
LunarMonthIndexForYear[56] = 693;	// 1957
LunarMonthIndexForYear[57] = 705;	// 1958
LunarMonthIndexForYear[58] = 717;	// 1959
LunarMonthIndexForYear[59] = 730;	// 1960
LunarMonthIndexForYear[60] = 742;	// 1961
LunarMonthIndexForYear[61] = 754;	// 1962
LunarMonthIndexForYear[62] = 767;	// 1963
LunarMonthIndexForYear[63] = 779;	// 1964
LunarMonthIndexForYear[64] = 791;	// 1965
LunarMonthIndexForYear[65] = 804;	// 1966
LunarMonthIndexForYear[66] = 816;	// 1967
LunarMonthIndexForYear[67] = 829;	// 1968
LunarMonthIndexForYear[68] = 841;	// 1969
LunarMonthIndexForYear[69] = 853;	// 1970
LunarMonthIndexForYear[70] = 866;	// 1971
LunarMonthIndexForYear[71] = 878;	// 1972
LunarMonthIndexForYear[72] = 890;	// 1973
LunarMonthIndexForYear[73] = 903;	// 1974
LunarMonthIndexForYear[74] = 915;	// 1975
LunarMonthIndexForYear[75] = 928;	// 1976
LunarMonthIndexForYear[76] = 940;	// 1977
LunarMonthIndexForYear[77] = 952;	// 1978
LunarMonthIndexForYear[78] = 965;	// 1979
LunarMonthIndexForYear[79] = 977;	// 1980
LunarMonthIndexForYear[80] = 989;	// 1981
LunarMonthIndexForYear[81] = 1002;	// 1982
LunarMonthIndexForYear[82] = 1014;	// 1983
LunarMonthIndexForYear[83] = 1026;	// 1984
LunarMonthIndexForYear[84] = 1039;	// 1985
LunarMonthIndexForYear[85] = 1051;	// 1986
LunarMonthIndexForYear[86] = 1064;	// 1987
LunarMonthIndexForYear[87] = 1076;	// 1988
LunarMonthIndexForYear[88] = 1088;	// 1989
LunarMonthIndexForYear[89] = 1101;	// 1990
LunarMonthIndexForYear[90] = 1113;	// 1991
LunarMonthIndexForYear[91] = 1125;	// 1992
LunarMonthIndexForYear[92] = 1138;	// 1993
LunarMonthIndexForYear[93] = 1150;	// 1994
LunarMonthIndexForYear[94] = 1163;	// 1995
LunarMonthIndexForYear[95] = 1175;	// 1996
LunarMonthIndexForYear[96] = 1187;	// 1997
LunarMonthIndexForYear[97] = 1200;	// 1998
LunarMonthIndexForYear[98] = 1212;	// 1999
LunarMonthIndexForYear[99] = 1224;	// 2000
LunarMonthIndexForYear[100] = 1237;	// 2001
LunarMonthIndexForYear[101] = 1249;	// 2002
LunarMonthIndexForYear[102] = 1261;	// 2003
LunarMonthIndexForYear[103] = 1274;	// 2004
LunarMonthIndexForYear[104] = 1286;	// 2005
LunarMonthIndexForYear[105] = 1299;	// 2006
LunarMonthIndexForYear[106] = 1311;	// 2007
LunarMonthIndexForYear[107] = 1323;	// 2008
LunarMonthIndexForYear[108] = 1336;	// 2009
LunarMonthIndexForYear[109] = 1348;	// 2010
LunarMonthIndexForYear[110] = 1360;	// 2011
LunarMonthIndexForYear[111] = 1373;	// 2012
LunarMonthIndexForYear[112] = 1385;	// 2013
LunarMonthIndexForYear[113] = 1398;	// 2014
LunarMonthIndexForYear[114] = 1410;	// 2015
LunarMonthIndexForYear[115] = 1422;	// 2016
LunarMonthIndexForYear[116] = 1435;	// 2017
LunarMonthIndexForYear[117] = 1447;	// 2018
LunarMonthIndexForYear[118] = 1459;	// 2019
LunarMonthIndexForYear[119] = 1472;	// 2020
LunarMonthIndexForYear[120] = 1484;	// 2021
LunarMonthIndexForYear[121] = 1496;	// 2022
LunarMonthIndexForYear[122] = 1509;	// 2023
LunarMonthIndexForYear[123] = 1521;	// 2024
LunarMonthIndexForYear[124] = 1534;	// 2025
LunarMonthIndexForYear[125] = 1546;	// 2026
LunarMonthIndexForYear[126] = 1558;	// 2027
LunarMonthIndexForYear[127] = 1571;	// 2028
LunarMonthIndexForYear[128] = 1583;	// 2029
LunarMonthIndexForYear[129] = 1595;	// 2030
LunarMonthIndexForYear[130] = 1608;	// 2031
LunarMonthIndexForYear[131] = 1620;	// 2032
LunarMonthIndexForYear[132] = 1633;	// 2033
LunarMonthIndexForYear[133] = 1645;	// 2034
LunarMonthIndexForYear[134] = 1657;	// 2035
LunarMonthIndexForYear[135] = 1670;	// 2036
LunarMonthIndexForYear[136] = 1682;	// 2037
LunarMonthIndexForYear[137] = 1694;	// 2038
LunarMonthIndexForYear[138] = 1707;	// 2039
LunarMonthIndexForYear[139] = 1719;	// 2040
LunarMonthIndexForYear[140] = 1731;	// 2041
LunarMonthIndexForYear[141] = 1744;	// 2042
LunarMonthIndexForYear[142] = 1756;	// 2043
LunarMonthIndexForYear[143] = 1769;	// 2044
LunarMonthIndexForYear[144] = 1781;	// 2045
LunarMonthIndexForYear[145] = 1793;	// 2046
LunarMonthIndexForYear[146] = 1806;	// 2047
LunarMonthIndexForYear[147] = 1818;	// 2048
LunarMonthIndexForYear[148] = 1830;	// 2049
LunarMonthIndexForYear[149] = 1843;	// 2050
LunarMonthIndexForYear[150] = 1855;	// 2051
LunarMonthIndexForYear[151] = 1867;	// 2052
LunarMonthIndexForYear[152] = 1880;	// 2053
LunarMonthIndexForYear[153] = 1892;	// 2054
LunarMonthIndexForYear[154] = 1905;	// 2055
LunarMonthIndexForYear[155] = 1917;	// 2056
LunarMonthIndexForYear[156] = 1929;	// 2057
LunarMonthIndexForYear[157] = 1942;	// 2058
LunarMonthIndexForYear[158] = 1954;	// 2059
LunarMonthIndexForYear[159] = 1966;	// 2060
LunarMonthIndexForYear[160] = 1979;	// 2061
LunarMonthIndexForYear[161] = 1991;	// 2062
LunarMonthIndexForYear[162] = 2004;	// 2063
LunarMonthIndexForYear[163] = 2016;	// 2064
LunarMonthIndexForYear[164] = 2028;	// 2065
LunarMonthIndexForYear[165] = 2041;	// 2066
LunarMonthIndexForYear[166] = 2053;	// 2067
LunarMonthIndexForYear[167] = 2065;	// 2068
LunarMonthIndexForYear[168] = 2078;	// 2069
LunarMonthIndexForYear[169] = 2090;	// 2070
LunarMonthIndexForYear[170] = 2103;	// 2071
LunarMonthIndexForYear[171] = 2115;	// 2072
LunarMonthIndexForYear[172] = 2127;	// 2073
LunarMonthIndexForYear[173] = 2140;	// 2074
LunarMonthIndexForYear[174] = 2152;	// 2075
LunarMonthIndexForYear[175] = 2164;	// 2076
LunarMonthIndexForYear[176] = 2177;	// 2077
LunarMonthIndexForYear[177] = 2189;	// 2078
LunarMonthIndexForYear[178] = 2201;	// 2079
LunarMonthIndexForYear[179] = 2214;	// 2080
LunarMonthIndexForYear[180] = 2226;	// 2081
LunarMonthIndexForYear[181] = 2239;	// 2082
LunarMonthIndexForYear[182] = 2251;	// 2083
LunarMonthIndexForYear[183] = 2263;	// 2084
LunarMonthIndexForYear[184] = 2276;	// 2085
LunarMonthIndexForYear[185] = 2288;	// 2086
LunarMonthIndexForYear[186] = 2300;	// 2087
LunarMonthIndexForYear[187] = 2313;	// 2088
LunarMonthIndexForYear[188] = 2325;	// 2089
LunarMonthIndexForYear[189] = 2338;	// 2090
LunarMonthIndexForYear[190] = 2350;	// 2091
LunarMonthIndexForYear[191] = 2362;	// 2092
LunarMonthIndexForYear[192] = 2375;	// 2093
LunarMonthIndexForYear[193] = 2387;	// 2094
LunarMonthIndexForYear[194] = 2399;	// 2095
LunarMonthIndexForYear[195] = 2412;	// 2096
LunarMonthIndexForYear[196] = 2424;	// 2097
LunarMonthIndexForYear[197] = 2436;	// 2098
LunarMonthIndexForYear[198] = 2449;	// 2099
LunarMonthIndexForYear[199] = 2461;	// 2100

// Array of dates of the solar terms for each year
var SolarTerms = new Array( TotalYears );
SolarTerms[0] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1901
SolarTerms[1] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 7, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1902
SolarTerms[2] = [ 6, 21, 5, 20, 7, 22, 6, 21, 7, 22, 7, 22, 8, 24, 9, 24, 9, 24, 9, 24, 8, 23, 8, 23 ];	// 1903
SolarTerms[3] = [ 7, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1904
SolarTerms[4] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1905
SolarTerms[5] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1906
SolarTerms[6] = [ 6, 21, 5, 20, 7, 22, 6, 21, 7, 22, 7, 22, 8, 24, 9, 24, 9, 24, 9, 24, 8, 23, 8, 23 ];	// 1907
SolarTerms[7] = [ 7, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1908
SolarTerms[8] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1909
SolarTerms[9] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1910
SolarTerms[10] = [ 6, 21, 5, 20, 7, 22, 6, 21, 7, 22, 7, 22, 8, 24, 9, 24, 9, 24, 9, 24, 8, 23, 8, 23 ];	// 1911
SolarTerms[11] = [ 7, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1912
SolarTerms[12] = [ 6, 20, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1913
SolarTerms[13] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1914
SolarTerms[14] = [ 6, 21, 5, 20, 6, 22, 6, 21, 6, 22, 7, 22, 8, 24, 8, 24, 9, 24, 9, 24, 8, 23, 8, 23 ];	// 1915
SolarTerms[15] = [ 6, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1916
SolarTerms[16] = [ 6, 20, 4, 19, 6, 21, 5, 21, 6, 21, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1917
SolarTerms[17] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1918
SolarTerms[18] = [ 6, 21, 5, 20, 6, 22, 6, 21, 6, 22, 7, 22, 8, 24, 8, 24, 9, 24, 9, 24, 8, 23, 8, 23 ];	// 1919
SolarTerms[19] = [ 6, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1920
SolarTerms[20] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1921
SolarTerms[21] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1922
SolarTerms[22] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 7, 22, 8, 24, 8, 24, 9, 24, 9, 24, 8, 23, 8, 23 ];	// 1923
SolarTerms[23] = [ 6, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1924
SolarTerms[24] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1925
SolarTerms[25] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1926
SolarTerms[26] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 7, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1927
SolarTerms[27] = [ 6, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1928
SolarTerms[28] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1929
SolarTerms[29] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1930
SolarTerms[30] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 7, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1931
SolarTerms[31] = [ 6, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1932
SolarTerms[32] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1933
SolarTerms[33] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1934
SolarTerms[34] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1935
SolarTerms[35] = [ 6, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1936
SolarTerms[36] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1937
SolarTerms[37] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1938
SolarTerms[38] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1939
SolarTerms[39] = [ 6, 21, 5, 20, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1940
SolarTerms[40] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1941
SolarTerms[41] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1942
SolarTerms[42] = [ 6, 21, 5, 19, 6, 21, 6, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1943
SolarTerms[43] = [ 6, 21, 5, 20, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1944
SolarTerms[44] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1945
SolarTerms[45] = [ 6, 20, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 8, 22 ];	// 1946
SolarTerms[46] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1947
SolarTerms[47] = [ 6, 21, 5, 20, 5, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1948
SolarTerms[48] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1949
SolarTerms[49] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 8, 22 ];	// 1950
SolarTerms[50] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 24, 8, 24, 8, 24, 9, 24, 8, 23, 8, 23 ];	// 1951
SolarTerms[51] = [ 6, 21, 5, 20, 5, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1952
SolarTerms[52] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1953
SolarTerms[53] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1954
SolarTerms[54] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1955
SolarTerms[55] = [ 6, 21, 5, 20, 5, 20, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1956
SolarTerms[56] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1957
SolarTerms[57] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1958
SolarTerms[58] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1959
SolarTerms[59] = [ 6, 21, 5, 19, 5, 20, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1960
SolarTerms[60] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1961
SolarTerms[61] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1962
SolarTerms[62] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1963
SolarTerms[63] = [ 6, 21, 5, 19, 5, 20, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1964
SolarTerms[64] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1965
SolarTerms[65] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1966
SolarTerms[66] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1967
SolarTerms[67] = [ 6, 21, 5, 19, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1968
SolarTerms[68] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1969
SolarTerms[69] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1970
SolarTerms[70] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 24, 9, 24, 8, 23, 8, 22 ];	// 1971
SolarTerms[71] = [ 6, 21, 5, 19, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1972
SolarTerms[72] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1973
SolarTerms[73] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1974
SolarTerms[74] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 22, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 8, 22 ];	// 1975
SolarTerms[75] = [ 6, 21, 5, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1976
SolarTerms[76] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1977
SolarTerms[77] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1978
SolarTerms[78] = [ 6, 21, 4, 19, 6, 21, 5, 21, 6, 21, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 8, 22 ];	// 1979
SolarTerms[79] = [ 6, 21, 5, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1980
SolarTerms[80] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1981
SolarTerms[81] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1982
SolarTerms[82] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 8, 23, 8, 24, 8, 23, 9, 24, 8, 23, 8, 22 ];	// 1983
SolarTerms[83] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1984
SolarTerms[84] = [ 5, 20, 4, 19, 5, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1985
SolarTerms[85] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1986
SolarTerms[86] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 24, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1987
SolarTerms[87] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 1988
SolarTerms[88] = [ 5, 20, 4, 19, 5, 20, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1989
SolarTerms[89] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 1990
SolarTerms[90] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1991
SolarTerms[91] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 1992
SolarTerms[92] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1993
SolarTerms[93] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1994
SolarTerms[94] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1995
SolarTerms[95] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 1996
SolarTerms[96] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 1997
SolarTerms[97] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 1998
SolarTerms[98] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 1999
SolarTerms[99] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2000
SolarTerms[100] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2001
SolarTerms[101] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2002
SolarTerms[102] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 2003
SolarTerms[103] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2004
SolarTerms[104] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2005
SolarTerms[105] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2006
SolarTerms[106] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 9, 24, 8, 23, 7, 22 ];	// 2007
SolarTerms[107] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2008
SolarTerms[108] = [ 5, 20, 4, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2009
SolarTerms[109] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2010
SolarTerms[110] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 23, 7, 22 ];	// 2011
SolarTerms[111] = [ 6, 21, 4, 19, 5, 20, 4, 20, 5, 20, 5, 21, 7, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2012
SolarTerms[112] = [ 5, 20, 4, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2013
SolarTerms[113] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2014
SolarTerms[114] = [ 6, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 22, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 2015
SolarTerms[115] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 7, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2016
SolarTerms[116] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2017
SolarTerms[117] = [ 5, 20, 4, 19, 5, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2018
SolarTerms[118] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 2019
SolarTerms[119] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2020
SolarTerms[120] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2021
SolarTerms[121] = [ 5, 20, 4, 19, 5, 20, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2022
SolarTerms[122] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 24, 8, 22, 7, 22 ];	// 2023
SolarTerms[123] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2024
SolarTerms[124] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2025
SolarTerms[125] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2026
SolarTerms[126] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2027
SolarTerms[127] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2028
SolarTerms[128] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2029
SolarTerms[129] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2030
SolarTerms[130] = [ 5, 20, 4, 19, 6, 21, 5, 20, 6, 21, 6, 21, 7, 23, 8, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2031
SolarTerms[131] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2032
SolarTerms[132] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2033
SolarTerms[133] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2034
SolarTerms[134] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2035
SolarTerms[135] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2036
SolarTerms[136] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2037
SolarTerms[137] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2038
SolarTerms[138] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2039
SolarTerms[139] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2040
SolarTerms[140] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 20, 5, 21, 7, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2041
SolarTerms[141] = [ 5, 20, 4, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2042
SolarTerms[142] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2043
SolarTerms[143] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 7, 23, 7, 22, 6, 21 ];	// 2044
SolarTerms[144] = [ 5, 20, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 7, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2045
SolarTerms[145] = [ 5, 20, 4, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2046
SolarTerms[146] = [ 5, 20, 4, 19, 6, 21, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 8, 23, 8, 23, 7, 22, 7, 22 ];	// 2047
SolarTerms[147] = [ 6, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 23, 7, 21, 6, 21 ];	// 2048
SolarTerms[148] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2049
SolarTerms[149] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2050
SolarTerms[150] = [ 5, 20, 4, 19, 5, 20, 5, 20, 5, 21, 6, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2051
SolarTerms[151] = [ 5, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 23, 7, 21, 6, 21 ];	// 2052
SolarTerms[152] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2053
SolarTerms[153] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2054
SolarTerms[154] = [ 5, 20, 4, 19, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2055
SolarTerms[155] = [ 5, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 23, 7, 21, 6, 21 ];	// 2056
SolarTerms[156] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2057
SolarTerms[157] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2058
SolarTerms[158] = [ 5, 20, 4, 19, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2059
SolarTerms[159] = [ 5, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2060
SolarTerms[160] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2061
SolarTerms[161] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2062
SolarTerms[162] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2063
SolarTerms[163] = [ 5, 20, 4, 19, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2064
SolarTerms[164] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2065
SolarTerms[165] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2066
SolarTerms[166] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2067
SolarTerms[167] = [ 5, 20, 4, 19, 5, 20, 4, 19, 4, 20, 5, 20, 6, 22, 6, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2068
SolarTerms[168] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2069
SolarTerms[169] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 20, 5, 21, 7, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2070
SolarTerms[170] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2071
SolarTerms[171] = [ 5, 20, 4, 19, 5, 20, 4, 19, 4, 20, 5, 20, 6, 22, 6, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2072
SolarTerms[172] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 7, 23, 7, 22, 6, 21 ];	// 2073
SolarTerms[173] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 20, 5, 21, 7, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2074
SolarTerms[174] = [ 5, 20, 4, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2075
SolarTerms[175] = [ 5, 20, 4, 19, 5, 20, 4, 19, 4, 20, 5, 20, 6, 22, 6, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2076
SolarTerms[176] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 7, 23, 7, 22, 6, 21 ];	// 2077
SolarTerms[177] = [ 5, 20, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 23, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2078
SolarTerms[178] = [ 5, 20, 4, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2079
SolarTerms[179] = [ 5, 20, 4, 19, 5, 20, 4, 19, 4, 20, 5, 20, 6, 22, 6, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2080
SolarTerms[180] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 23, 7, 21, 6, 21 ];	// 2081
SolarTerms[181] = [ 5, 20, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2082
SolarTerms[182] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2083
SolarTerms[183] = [ 5, 20, 4, 19, 4, 19, 4, 19, 4, 20, 5, 20, 6, 22, 6, 22, 6, 22, 7, 22, 6, 21, 6, 21 ];	// 2084
SolarTerms[184] = [ 4, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 23, 7, 21, 6, 21 ];	// 2085
SolarTerms[185] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 7, 21 ];	// 2086
SolarTerms[186] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2087
SolarTerms[187] = [ 5, 20, 4, 19, 4, 19, 4, 19, 4, 20, 4, 20, 6, 22, 6, 22, 6, 22, 7, 22, 6, 21, 6, 21 ];	// 2088
SolarTerms[188] = [ 4, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 23, 7, 21, 6, 21 ];	// 2089
SolarTerms[189] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2090
SolarTerms[190] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2091
SolarTerms[191] = [ 5, 20, 4, 19, 4, 19, 4, 19, 4, 20, 4, 20, 6, 22, 6, 22, 6, 22, 7, 22, 6, 21, 6, 21 ];	// 2092
SolarTerms[192] = [ 4, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 7, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2093
SolarTerms[193] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2094
SolarTerms[194] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2095
SolarTerms[195] = [ 5, 20, 4, 18, 4, 19, 4, 19, 4, 20, 4, 20, 6, 22, 6, 22, 6, 22, 7, 22, 6, 21, 6, 21 ];	// 2096
SolarTerms[196] = [ 4, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 20, 6, 22, 6, 22, 7, 22, 7, 22, 6, 21, 6, 21 ];	// 2097
SolarTerms[197] = [ 5, 19, 3, 18, 5, 20, 4, 19, 5, 20, 5, 21, 6, 22, 7, 22, 7, 22, 8, 23, 7, 22, 6, 21 ];	// 2098
SolarTerms[198] = [ 5, 20, 3, 18, 5, 20, 4, 20, 5, 21, 5, 21, 7, 22, 7, 23, 7, 23, 8, 23, 7, 22, 7, 21 ];	// 2099
SolarTerms[199] = [ 5, 20, 4, 18, 5, 20, 5, 20, 5, 21, 5, 21, 7, 23, 7, 23, 7, 23, 8, 23, 7, 22, 7, 22 ];	// 2100

// Names of the 24 solar terms in various languages
var EnglishSolarTerms = new Array( "Minor Cold", "Major Cold", "Start of Spring", "Rain Water", "Awakening of Insects", "Vernal Equinox", "Clear and Bright", "Grain Rain", "Start of Summer", "Grain Full", "Grain in Ear", "Summer Solstice", "Minor Heat", "Major Heat", "Start of Autumn", "Limit of Heat", "White Dew", "Autumnal Equinox", "Cold Dew", "Frost Descent", "Start of Winter", "Minor Snow", "Major Snow", "Winter Solstice" );
var ChineseSolarTerms = new Array( "小寒", "大寒", "立春", "雨水", "驚蟄", "春分", "清明", "穀雨", "立夏", "小滿", "芒種", "夏至", "小暑", "大暑", "立秋", "處暑", "白露", "秋分", "寒露", "霜降", "立冬", "小雪", "大雪", "冬至" );
var ChineseSolarTermsX = new Array( " xiǎohán", " dàhán", " lìchūn", " yǔshuǐ", " jīngzhé", " chūnfēn", " qīngmíng", " gǔyǔ", " lìxià", " xiǎomǎn", " mángzhǒng", " xiàzhì", " xiǎoshǔ", " dàshǔ", " lìqiū", " chǔshǔ", " báilù", " qiūfēn", " hánlù", " shuāngjiàng", " lìdōng", " xiǎoxuě", " dàxuě", " dōngzhì" );
var OldMandarinSolarTerms = new Array( "ꡛꡦꡓ ꡣꡋ", "ꡈꡗ ꡣꡋ", "ꡙꡞ ꡅꡦꡟꡋ", "ꡝꡦꡟ ꡚꡟꡠ", "ꡂꡞꡃ ꡄꡞ", "ꡅꡦꡟꡋ ꡤꡟꡋ", "ꡑꡞꡃ ꡏꡞꡃ", "ꡂꡟ ꡝꡦꡟ", "ꡙꡞ ꡜꡨ", "ꡛꡦꡓ ꡏꡡꡋ", "ꡏꡃ ꡆꡟꡃ", "ꡜꡨ ꡆꡞ", "ꡛꡦꡓ ꡚꡦꡟ", "ꡈꡗ ꡚꡦꡟ", "ꡙꡞ ꡑꡞꡓ", "ꡅꡦꡟ ꡚꡦꡟ", "ꡌꡗ ꡙꡟ", "ꡑꡞꡓ ꡤꡟꡋ", "ꡣꡋ ꡙꡟ", "ꡚꡜꡃ ꡂꡨꡃ", "ꡙꡞ ꡊꡟꡃ", "ꡛꡦꡓ ꡛꡧꡦ", "ꡈꡗ ꡛꡧꡦ", "ꡊꡟꡃ ꡆꡞ" );
var OldMandarinSolarTermsX = new Array( "sėw xan", "tay xan", "li čʽėun", "ʼėu šue", "giŋ či", "čʽėun fun", "tsʽiŋ miŋ", "gu ʼėu", "li hya", "sėw mon", "maŋ juŋ", "hya ji", "sėw šėu", "tay šėu", "li tsʽiw", "čʽėu šėu", "pay lu", "tsʽiw fun", "xan lu", "šhaŋ gyaŋ", "li duŋ", "sėw swė", "tay swė", "duŋ ji" );
var ManchuSolarTerms = new Array( "ᠠᠵᡳᡤᡝ ᡧᠠᡥᡡᡵᡠᠨ", "ᠠᠮᠪᠠ ᡧᠠᡥᡡᡵᡠᠨ", "ᠨᡳᠶᡝᠩᠨᡳᠶᡝᡵᡳ ᡩᠣᠰᡳᠮᠪᡳ", "ᠠᡤᠠ ᠮᡠᡴᡝ", "ᠪᡠᡨᡠᠨ ᠠᡧᡧᠠᠮᠪᡳ", "ᠨᡳᠶᡝᠩᠨᡳᠶᡝᡵᡳ ᡩᡠᠯᡳᠨ", "ᡥᠠᠩᠰᡳ", "ᠵᡝᡴᡠ ᠠᡤᠠ", "ᠵᡠᠸᠠᡵᡳ ᡩᠣᠰᡳᠮᠪᡳ", "ᠠᠵᡳᡤᡝ ᠵᠠᠯᡠᡴᠠ", "ᠮᠠᡳ᠌ᠰᡝ ᡠᡵᡝᠮᠪᡳ", "ᠵᡠᠸᠠᡵᡳ ᡨᡝᠨ", "ᠠᠵᡳᡤᡝ ᡥᠠᠯᡥᡡᠨ", "ᠠᠮᠪᠠ ᡥᠠᠯᡥᡡᠨ", "ᠪᠣᠯᠣᡵᡳ ᡩᠣᠰᡳᠮᠪᡳ", "ᡥᠠᠯᡥᡡᠨ ᠪᡝᡩᡝᡵᡝᠮᠪᡳ", "ᡧᠠᠨᠶᠠᠨ ᠰᡳᠯᡝᠩᡤᡳ", "ᠪᠣᠯᠣᡵᡳ ᡩᡠᠯᡳᠨ", "ᡧᠠᡥᡡᡵᡠᠨ ᠰᡳᠯᡝᠩᡤᡳ", "ᡤᡝᠴᡝᠨ ᡤᡝᠴᡝᠮᠪᡳ", "ᡨᡠᠸᡝᡵᡳ ᡩᠣᠰᡳᠮᠪᡳ", "ᠠᠵᡳᡤᡝ ᠨᡳᠮᠠᠩᡤᡳ", "ᠠᠮᠪᠠ ᠨᡳᠮᠠᠩᡤᡳ", "ᡨᡠᠸᡝᡵᡳ ᡨᡝᠨ" );
var ManchuSolarTermsX = new Array( "ajige šahūrun", "amba šahūrun", "niyengniyeri dosimbi", "aga muke", "butun aššambi", "niyengniyeri dulin", "hangsi", "jeku aga", "juwari dosimbi", "ajige jaluka", "maise urembi", "juwari ten", "ajige halhūn", "amba halhūn", "bolori dosimbi", "halhūn bederembi", "šanyan silenggi", "bolori dulin", "šahūrun silenggi", "gecen gecembi", "tuweri dosimbi", "ajige nimanggi", "amba nimanggi", "tuweri ten" );

// Names of the 12 Western calendar months in English
var EnglishSolarMonths = new Array( "Month", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December" );

// Names of the days of the weeks in various languages
var EnglishDayOfWeek = new Array( "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday" );
var ChineseDayOfWeek = new Array( "星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日" );

// Names of the 12 Chinese zodiacal animals in various languages
var EnglishAnimals = new Array( "rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig" );
var ChineseAnimals = new Array( "鼠", "牛", "虎", "兔", "龍", "蛇", "馬", "羊", "猴", "雞", "狗", "豬" );
var OldMandarinAnimals = new Array( "ꡚꡦꡟ", "ꡃꡞꡓ", "ꡜꡟ", "ꡉꡟ", "ꡙꡦꡟꡃ", "ꡚꡠ", "ꡏ", "ꡗꡃ", "ꡣꡞꡓ", "ꡂꡦꡞ", "ꡂꡜꡞꡓ", "ꡆꡦꡟ" );
var OldMandarinAnimalsX = new Array( "šėu", "ŋiw", "hu", "tʽu", "lėuŋ", "še", "ma", "yaŋ", "xiw", "gėi", "ghiw", "ǰėu" );
var ManchuAnimals = new Array( "ᠰᡳᠩᡤᡝᡵᡳ", "ᡳᡥᠠᠨ", "ᡨᠠᠰᡥᠠ", "ᡤᡡᠯᠮᠠᡥᡡᠨ", "ᠮᡠᡩᡠᡵᡳ", "ᠮᡝᡳᡥᡝ", "ᠮᠣᡵᡳᠨ", "ᡥᠣᠨᡳᠨ", "ᠪᠣᠨᡳᠣ", "ᠴᠣᡴᠣ", "ᡳᠨᡩᠠᡥᡡᠨ", "ᡠᠯᡤᡳᠶᠠᠨ" );
var ManchuAnimalsX = new Array( "singgeri", "ihan", "tasha", "gūlmahūn", "muduri", "meihe", "morin", "honin", "bonio", "coko", "indahūn", "ulgiyan" );
var JurchenAnimals = new Array( [ "J085-06", "J006-02" ], [ "J128-01", "J080-07" ], "J293-02", "J056-03", [ "J117-04", "J237-04" ], [ "J035-02", "J138-05" ], [ "J215-04", "J089-07" ], "J011-02", [ "J109-01", "J260-04" ], "J225-03", [ "J041-01", "J077-01" ], "J247-01" );
var JurchenAnimalsX = new Array( [ "ʃïn-", "-gə" ], [ "weixa-", "-an" ], "tasxa", "gulma", [ "mudu-", "-r" ], [ "mei-", "-xə" ], [ "mori-", "-in" ], "xoni", [ "mo-", "-non" ], "tixo", [ "inda-", "-xoŋ" ], "ulja" );
var MongolianAnimals = new Array( "ᠬᠤᠯᠤᠭᠠᠨ᠎ᠠ", "ᠦᠬᠡᠷ", "ᠪᠠᠷᠰ", "ᠲᠠᠤᠯᠠᠢ", "ᠯᠤᠤ", "ᠮᠣᠭᠠᠢ", "ᠮᠣᠷᠢᠨ", "ᠬᠣᠨᠢᠨ", "ᠪᠡᠴᠢᠨ", "ᠲᠠᠬᠢᠶ᠎ᠠ", "ᠨᠣᠬᠠᠢ", "ᠭᠠᠬᠠᠢ" );
var MongolianAnimalsX = new Array( "quluɣana", "üker", "bars", "taulai", "luu", "moɣai", "morin", "qonin", "bečin", "takiya", "noqai", "ɣaqai" );
var MongolianPhagspaAnimals = new Array( "ꡢꡟ ꡙꡟ ꡢ ꡋ", "ꡖꡦꡟ ꡁꡦꡘ", "ꡎꡘꡛ", "ꡉꡓ ꡙꡗꡞ", "ꡙꡟ", "ꡏꡡ ꡢꡡ ꡗꡞ", "ꡏꡡ ꡘꡞꡋ", "ꡢꡡ ꡋꡞꡋ", "ꡎꡦ ꡅꡞꡋ", "ꡉ ꡁꡞ ꡗ", "ꡋꡡ ꡢꡡ ꡗꡞ", "ꡢ ꡢꡗꡞ" );
var MongolianPhagspaAnimalsX = new Array( "qu lu qa na", "ʼėu kʽėr", "bars", "taw layi", "lu", "mo qoyi", "mo rin", "qo nin", "bė čʽin", "tʽa kʽi ya", "no qoyi", "qa qayi" );
var KhitanLargeAnimals = new Array( "E10E", "E1D1", "E0C4", [ "E06E", "E358" ], "E356", [ "E0C9", "E292" ], "E35C", "E359", [ "E0CB", "E292" ], "E10D", "E00E", "E0A5" );
var KhitanSmallAnimals = new Array( "𘳆𘲲", "𘭌", "𘭅𘭂𘯢", "𘬦𘰎𘯺", "𘰐", "𘰗𘭞𘯶", "𘲜𘰣", "𘱑𘯺", "𘮧𘯶𘯶", "𘰺𘯛𘯺", "𘰕𘯛", "𘱆" );
var KhitanSmallAnimalsX = new Array( "{?.hu} = rat", "{uni} = ox", "{qa.ha.as} = tiger", "{tau.lí.a} = rabbit", "{lu} = dragon", "{mu.ho.o} = snake", "{mo.ri} = horse", "{iam.a} = goat", "{p.o.o} = monkey", "{te.qo.a} = rooster", "{ńi.qo} = dog", "{ui} = pig" );
var TangutAnimals = new Array( "𘋇", "𗵊", "𗱈", "𗍍", "𗵃", "𗀋", "𘆽", "𘍂", "𘂶", "𗿼", "𗗻", "𗘅" );
var TangutAnimalsX = new Array( "xjwi", "mju̱", "le", "tser", "we", "phio", "gjij", "mjo", "wjị", "dźjwow", "na", "gju" );
var TangutAnimalsMiyake = new Array( "hwi", "mu", "li", "tsir", "vi", "pho", "ge", "mo", "vi", "jwon", "na", "gu" );

// File names of the 12 zodical animal images at <https://www.babelstone.co.uk/Calendar/Images>
// Images taken from "Manual of Mongolian Astrology and Divination" [Harvard-Yenching Institute: Scripta Mongolica IV] (Harvard University Press, 1969) pages 74-85.
var AnimalImages1 = new Array( "1_rat", "1_ox", "1_tiger", "1_rabbit", "1_dragon", "1_snake", "1_horse", "1_goat", "1_monkey", "1_rooster", "1_dog", "1_pig" );

// Names of the 5 elements or colours in various languages (mapped to the ten heavenly stems)
var EnglishElements = new Array( "wood", "fire", "earth", "gold", "water" );
var EnglishColours = new Array( "green", "red", "yellow", "white", "black" );
var ChineseElements = new Array( "木", "火", "土", "金", "水" );
var OldMandarinElements = new Array( "ꡏꡟ", "ꡜꡧꡡ", "ꡉꡟ", "ꡂꡞꡏ", "ꡚꡟꡠ" );
var OldMandarinElementsX = new Array( "mu", "hwo", "tʽu", "gim", "šue" );
var JurchenColours = new Array( [ "J260-04", "J246-01" ], [ "J235-02", "J246-01" ], [ "J185-06", "J246-01" ], [ "J098-03", "J246-01" ], [ "J093-02", "J296-03" ] );
var JurchenColoursX = new Array( [ "non-", "-giɛn" ], [ "fula-", "-giɛn" ], [ "so-", "-giɛn" ], [ "ʃaŋ-", "-giɛn" ], [ "saxa-", "-lia" ] );
var KhitanLargeColours = new Array( "E241", "E1D0", "E0C3", "E10C", "E1D3" );

// There are at least two variants each for green, red and black, and undotted and dotted forms of gold and white,
// but they are used inconsistently, and the same animal may be preceded by different forms in different inscriptions,
// and not all colour/animal combinations are attested, so we simply use the same colour form before all animals
var KhitanSmallColours = new Array( [ "𘰷𘱹𘮄", "𘰷𘱹𘰹" ], [ "𘱄𘱹𘮄", "𘱄𘱹𘰹" ], [ "𘮝", "𘮞" ], [ "𘬈", "𘬉" ], [ "𘯍𘲚", "𘯍𘮡" ] );
var KhitanSmallColoursX = new Array( [ "{s.iau.qú} = green", "{s.iau.qu} = green" ], [ "{l.iau.qú} = red", "{l.iau.qu} = red" ], [ "gold", "gold♂" ], [ "white", "white♂" ], [ "{yô.ú} = black", "{yô.iú} = black" ] );

// Names of the 10 heavenly stems in various languages
var ChineseStems = new Array( "甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸" );
var ChineseStemsX = new Array( "jiǎ", "yǐ", "bǐng", "dīng", "wù", "jǐ", "gēng", "xīn", "rén", "guǐ" );
var OldMandarinStems = new Array( "ꡂꡨ", "ꡖꡞ", "ꡎꡞꡃ", "ꡊꡞꡃ", "ꡏꡟꡓ", "ꡂꡞ", "ꡂꡦꡞꡃ", "ꡛꡞꡋ", "ꡔꡞꡏ", "ꡂꡦꡟꡠ" );
var OldMandarinStemsX = new Array( "gya", "·i", "biŋ", "diŋ", "muw", "gi", "gėiŋ", "sin", "žim", "gėue" );

// Classical Mongolian texts normally use transliterations of the Chinese stem names (modern Mongolian uses the five colours)
// We use the spellings given in Grøbech and Krueger, "An Introduction to Classical (Literary) Mongolian" (Otto Harrassowitz, 1976).
var MongolianStems = new Array( "ᠭᠠ", "ᠶᠢ", "ᠪᠢᠩ", "ᠳᠢᠩ", "ᠤ", "ᠭᠢ", "ᠭᠢᠩ", "ᠰᠢᠨ", "ᠱᠢᠮ", "ᠭᠦᠢ" );
var MongolianStemsX = new Array( "ga", "yi", "bing", "ding", "u", "gi", "ging", "sin", "šim", "güi" );

// Extant Mongolian Phags-pa inscriptions and texts don't use the stems in naming years
// so these are reconstructed from the above Mongolian forms
var MongolianPhagspaStems = new Array( "ꡂ", "ꡗꡞ", "ꡎꡞꡃ", "ꡊꡞꡃ", "ꡟ", "ꡂꡞ", "ꡂꡞꡃ", "ꡛꡞꡋ", "ꡚꡞꡏ", "ꡂꡦꡟꡠ" );
var MongolianPhagspaStemsX = new Array( "ga", "yi", "biŋ", "diŋ", "u", "gi", "giŋ", "sin", "šim", "gėue" );

var ManchuStems = new Array( "ᠨᡳᠣᠸᠠᠩᡤᡳᠶᠠᠨ", "ᠨᡳᠣᡥᠣᠨ", "ᡶᡠᠯᡤᡳᠶᠠᠨ", "ᡶᡠᠯᠠᡥᡡᠨ", "ᠰᡠᠸᠠᠶᠠᠨ", "ᠰᠣᡥᠣᠨ", "ᡧᠠᠨᠶᠠᠨ", "ᡧᠠᡥᡡᠨ", "ᠰᠠᡥᠠᠯᡳᠶᠠᠨ", "ᠰᠠᡥᠠᡥᡡᠨ" );
var ManchuStemsX = new Array( "niowanggiyan", "niohon", "fulgiyan", "fulahūn", "suwayan", "sohon", "šanyan", "šahūn", "sahaliyan", "sahahūn" );
var ManchuStemColours = new Array( "green", "greenish", "red", "redish", "yellow", "yellowish", "white", "whitish", "black", "blackish" );
var TangutStems = new Array( "𗛴", "𗼴", "𘔁", "𗸃", "𗍗", "𗽬", "𗯝", "𘏡", "𗋌", "𘃠" );
var TangutStemsX = new Array( "nẹj", "ljịj", "bji", "we", "we", "tshjị", "lhej", "khie̱j", "nej", "du̱" );
var TangutStemsMiyake = new Array( "ne", "le", "bi", "vi", "vi", "tshi", "lhe", "khe", "ne", "du" );

// Names of the 12 earthly branches in various languages (where different from the 12 zodiacal animals)
var ChineseBranches = new Array( "子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥" );
var ChineseBranchesX = new Array( "zǐ", "chǒu", "yín", "mǎo", "chén", "sì", "wǔ", "wèi", "shēn", "yǒu", "xū", "hài" );
var OldMandarinBranches = new Array( "ꡒꡜꡞ", "ꡅꡞꡓ", "ꡗꡞꡋ", "ꡏꡓ", "ꡚꡞꡋ", "ꡕꡜꡞ", "ꡟ", "ꡓꡞ", "ꡚꡞꡋ", "ꡗꡞꡓ", "ꡛꡦꡟ", "ꡣꡗ" );
var OldMandarinBranchesX = new Array( "dzhi", "čʽiw", "yin", "maw", "šin", "zhi", "u", "wi", "šin", "yiw", "sėu", "xay" );

// Names for the lunar months in various languages (first element is the word for "month")
var EnglishMonths = new Array( "month", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth" );
var ChineseMonths = new Array( "月", "正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二" );
var OldMandarinMonths = new Array( "ꡝꡧꡦ", "ꡆꡞꡃ", "ꡔꡞ", "ꡛꡏ", "ꡛꡜꡞ", "ꡟ", "ꡙꡦꡟ", "ꡑꡞ", "ꡎ", "ꡂꡞꡓ", "ꡚꡞ", "ꡚꡞ ꡗꡞ", "ꡚꡞ ꡔꡞ" );
var OldMandarinMonthsX = new Array( "ʼwė", "ǰiŋ", "ži", "sam", "shi", "u", "lėu", "tsʽi", "ba", "giw", "ši", "ši yi", "ši ži" );
var ManchuMonths = new Array( "ᠪᡳᠶᠠ", "ᠠᠨᡳᠶᠠ", "ᠵᡠᠸᡝ", "ᡳᠯᠠᠨ", "ᡩᡠᡳ᠌ᠨ", "ᠰᡠᠨᠵᠠ", "ᠨᡳᠩᡤᡠᠨ", "ᠨᠠᡩᠠᠨ", "ᠵᠠᡴᡡᠨ", "ᡠᠶᡠᠨ", "ᠵᡠᠸᠠᠨ", "ᠣᠮᡧᠣᠨ", "ᠵᠣᡵᡤᠣᠨ" );
var ManchuMonthsX = new Array( "biya", "aniya", "juwe", "ilan", "duin", "sunja", "ninggun", "nadan", "jakūn", "uyun", "juwan", "omšon", "jorgon" );
var JurchenMonths = new Array( "J255-01", "J206-03", "J200-02", "J270-05", "J058-02", "J270-07", "J277-02", "J020-01", "J020-02", "J179-02", "J024-04", [ "J024-04", "J200-01" ], [ "J024-04", "J200-02" ] );
var JurchenMonthsX = new Array( "bia", "nienie", "dʒo", "ilan", "duin", "ʃundʒa", "niŋgu", "nadan", "dʒakun", "ujewun", "dʒua", [ "dʒua", "əmu" ], [ "dʒua", "dʒo" ] );

// There are various systems of naming months in Mongolian (see Brian Gregory Baumann, 
// "Divine Knowledge: Buddhist Mathematics According to the Anoymous Manual of Mongolian Astrology and Divination" (Brill, 2008) pp.70-83).
// We follow the system used in extant Mongolian Phags-pa texts ("Black Chinese Mathematics" in Table IV.8 in Baumann pp.72-73).
var MongolianMonths = new Array( "ᠰᠠᠷ᠎ᠠ", "ᠬᠠᠪᠤᠷ ᠤᠨ ᠲᠡᠷᠢᠭᠦᠨ", "ᠬᠠᠪᠤᠷ ᠤᠨ ᠳᠤᠮᠳᠠᠳᠤ", "ᠬᠠᠪᠤᠷ ᠤᠨ ᠡᠴᠦᠰ", "ᠵᠤᠨ ᠤ ᠲᠡᠷᠢᠭᠦᠨ", "ᠵᠤᠨ ᠤ ᠳᠤᠮᠳᠠᠳᠤ", "ᠵᠤᠨ ᠤ ᠡᠴᠦᠰ", "ᠨᠠᠮᠤᠷ ᠤᠨ ᠲᠡᠷᠢᠭᠦᠨ", "ᠨᠠᠮᠤᠷ ᠤᠨ ᠳᠤᠮᠳᠠᠳᠤ", "ᠨᠠᠮᠤᠷ ᠤᠨ ᠡᠴᠦᠰ", "ᠡᠪᠦᠯ ᠦᠨ ᠲᠡᠷᠢᠭᠦᠨ", "ᠡᠪᠦᠯ ᠦᠨ ᠳᠤᠮᠳᠠᠳᠤ", "ᠡᠪᠦᠯ ᠦᠨ ᠡᠴᠦᠰ" );
var MongolianMonthsX = new Array( "sara", "qabur-un terigün", "qabur-un dumdadu", "qabur-un ečüs", "ǰun-u terigün", "ǰun-u dumdadu", "ǰun-u ečüs", "namur-un terigün", "namur-un dumdadu", "namur-un ečüs", "ebül-ün terigün", "ebül-ün dumdadu", "ebül-ün ečüs" );
var MongolianPhagspaMonths = new Array( "ꡕ ꡘ", "ꡢ ꡎꡟ ꡘꡟꡋ ꡉꡦ ꡘꡞ ꡖꡟꡋ", "ꡢ ꡎꡟ ꡘꡟꡋ ꡊꡟꡏ ꡊ ꡊꡟ", "ꡢ ꡎꡟ ꡘꡟꡋ ꡜꡦ ꡅꡟꡛ", "ꡆꡟ ꡋꡟ ꡉꡦ ꡘꡞ ꡖꡟꡋ", "ꡆꡟ ꡋꡟ ꡊꡟꡏ ꡊ ꡊꡟ", "ꡆꡟ ꡋꡟ ꡜꡦ ꡅꡟꡛ", "ꡋ ꡏꡟ ꡘꡟꡋ ꡉꡦ ꡘꡞ ꡖꡟꡋ", "ꡋ ꡏꡟ ꡘꡟꡋ ꡊꡟꡏ ꡊ ꡊꡟ", "ꡋ ꡏꡟ ꡘꡟꡋ ꡜꡦ ꡅꡟꡛ", "ꡝꡦꡟ ꡎꡟ ꡙꡟꡋ ꡉꡦ ꡘꡞ ꡖꡟꡋ", "ꡝꡦꡟ ꡎꡟ ꡙꡟꡋ ꡊꡟꡏ ꡊ ꡊꡟ", "ꡝꡦꡟ ꡎꡟ ꡙꡟꡋ ꡜꡦ ꡅꡟꡛ" );
var MongolianPhagspaMonthsX = new Array( "zara", "qa bu run tʽė ri ·un", "qa bu run dum da du", "qa bu run hė čʽus", "ǰu nu tʽė ri ·un", "ǰu nu dum da du", "ǰu nu hė čʽus", "na mu run tʽė ri ·un", "na mu run dum da du", "na mu run hė čʽus", "ʼėu bu lun tʽė ri ·un", "ʼėu bu lun dum da du", "ʼėu bu lun hė čʽus" );
var KhitanLargeMonths = new Array( "E0C6", "E472", "E09A", "E0F9", "E107", "E06E", "E1C1", "E0C5", "E0C8", "E047", "E0C7", [ "E0C7", "E22D" ], [ "E0C7", "E09A" ] );
var KhitanSmallMonths = new Array( "𘭧", "𘱘", "𘲝", "𘯙", "𘲂", "𘬦", "𘭬", "𘲧", "𘬌", "𘬪", "𘰯", [ "𘰯", "𘬣" ], [ "𘰯", "𘲝" ] );
var KhitanSmallMonthsX = new Array( "month", "{nai} = head", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", [ "ten", "one" ], [ "ten", "two" ] );
var TangutMonths = new Array( "𗼑", "𗩭", "𗍫", "𘕕", "𗥃", "𗏁", "𗤁", "𗒹", "𘉋", "𗢭", "𗰗", [ "𗰗", "𘈩" ], [ "𗰗", "𗍫" ] );
var TangutMonthsX = new Array( "lhjị", "tśjow", "njɨ̱", "sọ", "ljɨr", "ŋwə", "tśhjiw", "śjạ", "·jar", "gjɨ̱", "ɣạ", [ "ɣạ", "lew" ], [ "ɣạ", "njɨ̱" ] );
var TangutMonthsMiyake = new Array( "lhi", "chon", "ny", "so", "lyr", "ngwy", "chhiw", "sha", "ar", "gy", "gha", [ "gha", "lew" ], [ "gha", "ny" ] );

// Names for the lunar days in various languages (first element is the word for "day")
var EnglishDays = new Array( "day", "1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10", "11th", "12th", "13th", "14th", "15th", "16th", "17th", "18th", "19th", "20th", "21st", "22nd", "23rd", "24th", "25th", "26th", "27th", "28th", "29th", "30th", "31st" );
var ChineseDays = new Array( "日", "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十", "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十", "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十" );
var ChineseDaysX = new Array( "rì", "chūyī", "chū'èr", "chūsān", "chūsì", "chūwǔ", "chūliù", "chūqī", "chūbā", "chūjiǔ", "chūshí", "shíyī", "shí'èr", "shísān", "shísì", "shíwǔ", "shíliù", "shíqī", "shíbā", "shíjiǔ", "èrshí", "niànyī", "niàn'èr", "niànsān", "niànsì", "niànwǔ", "niànliù", "niànqī", "niànbā", "niànjiǔ", "sānshí" );
var OldMandarinDays = new Array( "ꡔꡞ", "ꡅꡟ ꡗꡞ", "ꡅꡟ ꡔꡞ", "ꡅꡟ ꡛꡏ", "ꡅꡟ ꡛꡜꡞ", "ꡅꡟ ꡟ", "ꡅꡟ ꡙꡦꡟ", "ꡅꡟ ꡑꡞ", "ꡅꡟ ꡎ", "ꡅꡟ ꡂꡞꡓ", "ꡅꡟ ꡚꡞ", "ꡚꡞ ꡗꡞ", "ꡚꡞ ꡔꡞ", "ꡚꡞ ꡛꡏ", "ꡚꡞ ꡛꡜꡞ", "ꡚꡞ ꡟ", "ꡚꡞ ꡙꡦꡟ", "ꡚꡞ ꡑꡞ", "ꡚꡞ ꡎ", "ꡚꡞ ꡂꡞꡓ", "ꡔꡞ ꡚꡞ", "ꡔꡞ ꡚꡞ ꡗꡞ", "ꡔꡞ ꡚꡞ ꡔꡞ", "ꡔꡞ ꡚꡞ ꡛꡏ", "ꡔꡞ ꡚꡞ ꡛꡜꡞ", "ꡔꡞ ꡚꡞ ꡟ", "ꡔꡞ ꡚꡞ ꡙꡦꡟ", "ꡔꡞ ꡚꡞ ꡑꡞ", "ꡔꡞ ꡚꡞ ꡎ", "ꡔꡞ ꡚꡞ ꡂꡞꡓ", "ꡛꡏ ꡚꡞ" );
var OldMandarinDaysX = new Array( "ži", "čʽu yi", "čʽu ži", "čʽu sam", "čʽu shi", "čʽu u", "čʽu lėu", "čʽu tsʽi", "čʽu ba", "čʽu giw", "čʽu ši", "ši yi", "ši ži", "ši sam", "ši shi", "ši u", "ši lėu", "ši tsʽi", "ši ba", "ši giw", "ži ši", "ži ši yi", "ži ši ži", "ži ši sam", "ži ši shi", "ži ši u", "ži ši lėu", "ži ši tsʽi", "ži ši ba", "ži ši giw", "sam ši" );
var ManchuDays = new Array( "ᡳᠨᡝᠩᡤᡳ", "ᡳᠴᡝ", "ᡳᠴᡝ ᠵᡠᠸᡝ", "ᡳᠴᡝ ᡳᠯᠠᠨ", "ᡳᠴᡝ ᡩᡠᡳ᠌ᠨ", "ᡳᠴᡝ ᠰᡠᠨᠵᠠ", "ᡳᠴᡝ ᠨᡳᠩᡤᡠᠨ", "ᡳᠴᡝ ᠨᠠᡩᠠᠨ", "ᡳᠴᡝ ᠵᠠᡴᡡᠨ", "ᡳᠴᡝ ᡠᠶᡠᠨ", "ᡳᠴᡝ ᠵᡠᠸᠠᠨ", "ᠵᡠᠸᠠᠨ ᡝᠮᡠ", "ᠵᡠᠸᠠᠨ ᠵᡠᠸᡝ", "ᠵᡠᠸᠠᠨ ᡳᠯᠠᠨ", "ᠵᡠᠸᠠᠨ ᡩᡠᡳ᠌ᠨ", "ᡨᠣᡶᠣᡥᠣᠨ", "ᠵᡠᠸᠠᠨ ᠨᡳᠩᡤᡠᠨ", "ᠵᡠᠸᠠᠨ ᠨᠠᡩᠠᠨ", "ᠵᡠᠸᠠᠨ ᠵᠠᡴᡡᠨ", "ᠵᡠᠸᠠᠨ ᡠᠶᡠᠨ", "ᠣᡵᡳᠨ", "ᠣᡵᡳᠨ ᡝᠮᡠ", "ᠣᡵᡳᠨ ᠵᡠᠸᡝ", "ᠣᡵᡳᠨ ᡳᠯᠠᠨ", "ᠣᡵᡳᠨ ᡩᡠᡳ᠌ᠨ", "ᠣᡵᡳᠨ ᠰᡠᠨᠵᠠ", "ᠣᡵᡳᠨ ᠨᡳᠩᡤᡠᠨ", "ᠣᡵᡳᠨ ᠨᠠᡩᠠᠨ", "ᠣᡵᡳᠨ ᠵᠠᡴᡡᠨ", "ᠣᡵᡳᠨ ᡠᠶᡠᠨ", "ᡤᡡᠰᡳᠨ" );
var ManchuDaysX = new Array( "inenggi", "ice", "ice juwe", "ice ilan", "ice duin", "ice sunja", "ice ninggun", "ice nadan", "ice jakūn", "ice uyun", "ice juwan", "juwan emu", "juwan juwe", "juwan ilan", "juwan duin", "tofohon", "juwan ninggun", "juwan nadan", "juwan jakūn", "juwan uyun", "orin", "orin emu", "orin juwe", "orin ilan", "orin duin", "orin sunja", "orin ninggun", "orin nadan", "orin jakūn", "orin uyun", "gūsin" );
var MongolianDays = new Array( "ᠬᠣᠨᠣᠭ", "ᠨᠢᠭᠡᠨ ᠰᠢᠨᠡ", "ᠬᠣᠶᠠᠷ ᠰᠢᠨᠡ", "ᠭᠤᠷᠪᠠᠨ ᠰᠢᠨᠡ", "ᠳᠥᠷᠪᠡᠨ ᠰᠢᠨᠡ", "ᠲᠠᠪᠤᠨ ᠰᠢᠨᠡ", "ᠵᠢᠷᠭᠤᠭᠠᠨ ᠰᠢᠨᠡ", "ᠳᠣᠯᠣᠭᠠᠨ ᠰᠢᠨᠡ", "ᠨᠠᠢᠮᠠᠨ ᠰᠢᠨᠡ", "ᠶᠢᠰᠦᠨ ᠰᠢᠨᠡ", "ᠠᠷᠪᠠᠨ ᠰᠢᠨᠡ", "ᠠᠷᠪᠠᠨ ᠨᠢᠭᠡᠨ", "ᠠᠷᠪᠠᠨ ᠬᠣᠶᠠᠷ", "ᠠᠷᠪᠠᠨ ᠭᠤᠷᠪᠠᠨ", "ᠠᠷᠪᠠᠨ ᠳᠥᠷᠪᠡᠨ", "ᠠᠷᠪᠠᠨ ᠲᠠᠪᠤᠨ", "ᠠᠷᠪᠠᠨ ᠵᠢᠷᠭᠤᠭᠠᠨ", "ᠠᠷᠪᠠᠨ ᠳᠣᠯᠣᠭᠠᠨ", "ᠠᠷᠪᠠᠨ ᠨᠠᠢᠮᠠᠨ", "ᠠᠷᠪᠠᠨ ᠶᠢᠰᠦᠨ", "ᠬᠣᠷᠢᠨ", "ᠬᠣᠷᠢᠨ ᠨᠢᠭᠡᠨ", "ᠬᠣᠷᠢᠨ ᠬᠣᠶᠠᠷ", "ᠬᠣᠷᠢᠨ ᠭᠤᠷᠪᠠᠨ", "ᠬᠣᠷᠢᠨ ᠳᠥᠷᠪᠡᠨ", "ᠬᠣᠷᠢᠨ ᠲᠠᠪᠤᠨ", "ᠬᠣᠷᠢᠨ ᠵᠢᠷᠭᠤᠭᠠᠨ", "ᠬᠣᠷᠢᠨ ᠳᠣᠯᠣᠭᠠᠨ", "ᠬᠣᠷᠢᠨ ᠨᠠᠢᠮᠠᠨ", "ᠬᠣᠷᠢᠨ ᠶᠢᠰᠦᠨ", "ᠭᠤᠴᠢᠨ" );
var MongolianDaysX = new Array( "qonoɣ", "nigen sine", "qoyar sine", "ɣurban sine", "dörben sine", "tabun sine", "ǰirɣuɣan sine", "doloɣan sine", "naiman sine", "yisün sine", "arban sine", "arban nigen", "arban qoyar", "arban ɣurban", "arban dörben", "arban tabun", "arban ǰirɣuɣan", "arban doloɣan", "arban naiman", "arban yisün", "qorin", "qorin nigen", "qorin qoyar", "qorin ɣurban", "qorin dörben", "qorin tabun", "qorin ǰirɣuɣan", "qorin doloɣan", "qorin naiman", "qorin yisün", "ɣučin" );
var MongolianPhagspaDays = new Array( "ꡢꡡ ꡋꡡꡢ", "ꡋꡞ ꡁꡦꡋ ꡚꡞ ꡋꡦ", "ꡢꡡ ꡗꡘ ꡚꡞ ꡋꡦ", "ꡢꡟꡘ ꡎꡋ ꡚꡞ ꡋꡦ", "ꡊꡦꡡꡘ ꡎꡦꡋ ꡚꡞ ꡋꡦ", "ꡉ ꡎꡟꡋ ꡚꡞ ꡋꡦ", "ꡆꡞꡘ ꡢꡡ ꡖꡋ ꡚꡞ ꡋꡦ", "ꡊꡡ ꡙꡡ ꡖꡋ ꡚꡞ ꡋꡦ", "ꡋꡗꡞ ꡏꡋ ꡚꡞ ꡋꡦ", "ꡗꡞ ꡛꡟꡋ ꡚꡞ ꡋꡦ", "ꡜꡘ ꡎꡋ ꡚꡞ ꡋꡦ", "ꡜꡘ ꡎꡋ ꡋꡞ ꡁꡦꡋ", "ꡜꡘ ꡎꡋ ꡢꡡ ꡗꡘ", "ꡜꡘ ꡎꡋ ꡢꡟꡘ ꡎꡋ", "ꡜꡘ ꡎꡋ ꡊꡦꡡꡘ ꡎꡦꡋ", "ꡜꡘ ꡎꡋ ꡉ ꡎꡟꡋ", "ꡜꡘ ꡎꡋ ꡆꡞꡘ ꡢꡡ ꡖꡋ", "ꡜꡘ ꡎꡋ ꡊꡡ ꡙꡡ ꡖꡋ", "ꡜꡘ ꡎꡋ ꡋꡗꡞ ꡏꡋ", "ꡜꡘ ꡎꡋ ꡗꡞ ꡛꡟꡋ", "ꡢꡡ ꡘꡞꡋ", "ꡢꡡ ꡘꡞꡋ ꡋꡞ ꡁꡦꡋ", "ꡢꡡ ꡘꡞꡋ ꡢꡡ ꡗꡘ", "ꡢꡡ ꡘꡞꡋ ꡢꡟꡘ ꡎꡋ", "ꡢꡡ ꡘꡞꡋ ꡊꡦꡡꡘ ꡎꡦꡋ", "ꡢꡡ ꡘꡞꡋ ꡉ ꡎꡟꡋ", "ꡢꡡ ꡘꡞꡋ ꡆꡞꡘ ꡢꡡ ꡖꡋ", "ꡢꡡ ꡘꡞꡋ ꡊꡡ ꡙꡡ ꡖꡋ", "ꡢꡡ ꡘꡞꡋ ꡋꡗꡞ ꡏꡋ", "ꡢꡡ ꡘꡞꡋ ꡗꡞ ꡛꡟꡋ", "ꡢꡟ ꡅꡞꡋ" );
var MongolianPhagspaDaysX = new Array( "qo noq", "ni kʽėn ši nė", "qo yar ši nė", "qur ban ši nė", "dėor bėn ši nė", "tʽa bun ši nė", "ǰir qo ·an ši nė", "do lo ·an ši nė", "nayi man ši nė", "yi sun ši nė", "har ban ši nė", "har ban ni kʽėn", "har ban qo yar", "har ban qur ban", "har ban dėor bėn", "har ban tʽa bun", "har ban ǰir qo ·an", "har ban do lo ·an", "har ban nayi man", "har ban yi sun", "qo rin", "qo rin ni kʽėn", "qo rin qo yar", "qo rin qur ban", "qo rin dėor bėn", "qo rin tʽa bun", "qo rin ǰir qo ·an", "qo rin do lo ·an", "qo rin nayi man", "qo rin yi sun", "qu čʽin" );

// Day names tend to be different between Jin dynasty and Ming dynasty sources
var JurchenDaysJin = new Array( "J124-01", "J200-01", "J200-02", "J270-05", "J058-02", "J270-07", "J277-02", "J020-01", "J020-02", "J179-02", "J024-04", "J257-01", "J204-01", "J093-05", "J083-04", "J027-02", "J144-03", "J083-03", "J200-05", "J018-04", "J144-02", [ "J144-02", "J200-01" ], [ "J144-02", "J200-02" ], [ "J144-02", "J270-05" ], [ "J144-02", "J058-02" ], [ "J144-02", "J270-07" ], [ "J144-02", "J277-02" ], [ "J144-02", "J020-01" ], [ "J144-02", "J020-02" ], [ "J144-02", "J179-02" ], "J242-05" );
var JurchenDaysJinX = new Array( "inəŋgi", "əmu", "dʒo", "ilan", "duin", "ʃundʒa", "niŋgu", "nadan", "dʒakun", "ujewun", "dʒua", "omʃo", "dʒïrxon", "gorxon", "durxon", "toboxon", "nixun", "darxon", "niuxun", "onioxon", "orin", [ "orin", "əmu" ], [ "orin", "dʒo" ], [ "orin", "ilan" ], [ "orin", "duin" ], [ "orin", "ʃundʒa" ], [ "orin", "niŋgu" ], [ "orin", "nadan" ], [ "orin", "dʒakun" ], [ "orin", "ujewun" ], "guʃïn" );
var JurchenDaysMing = new Array( "J124-01", "J105-03", [ "J105-03", "J200-02" ], [ "J105-03", "J270-05" ], [ "J105-03", "J058-02" ], [ "J105-03", "J270-07" ], [ "J105-03", "J277-02" ], [ "J105-03", "J020-01" ], [ "J105-03", "J020-02" ], [ "J105-03", "J179-02" ], [ "J105-03", "J024-04" ], [ "J024-04", "J200-01" ], [ "J024-04", "J200-02" ], [ "J024-04", "J270-05" ], [ "J024-04", "J058-02" ], [ "J024-04", "J270-07" ], [ "J024-04", "J277-02" ], [ "J024-04", "J020-01" ], [ "J024-04", "J020-02" ], [ "J024-04", "J179-02" ], [ "J200-02", "J024-04" ], [ "J200-02", "J024-04", "J200-01" ], [ "J200-02", "J024-04", "J200-02" ], [ "J200-02", "J024-04", "J270-05" ], [ "J200-02", "J024-04", "J058-02" ], [ "J200-02", "J024-04", "J270-07" ], [ "J200-02", "J024-04", "J277-02" ], [ "J200-02", "J024-04", "J020-01" ], [ "J200-02", "J024-04", "J020-02" ], [ "J200-02", "J024-04", "J179-02" ], [ "J270-05", "J024-04" ] );
var JurchenDaysMingX = new Array( "inəŋgi", "itʃə", [ "itʃə", "dʒo" ], [ "itʃə", "ilan" ], [ "itʃə", "duin" ], [ "itʃə", "ʃundʒa" ], [ "itʃə", "niŋgu" ], [ "itʃə", "nadan" ], [ "itʃə", "dʒakun" ], [ "itʃə", "ujewun" ], [ "itʃə", "dʒua" ], [ "dʒua", "əmu" ], [ "dʒua", "dʒo" ], [ "dʒua", "ilan" ], [ "dʒua", "duin" ], [ "dʒua", "ʃundʒa" ], [ "dʒua", "niŋgu" ], [ "dʒua", "nadan" ], [ "dʒua", "dʒakun" ], [ "dʒua", "ujewun" ], [ "dʒo", "dʒua" ], [ "dʒo", "dʒua", "əmu" ], [ "dʒo", "dʒua", "dʒo" ], [ "dʒo", "dʒua", "ilan" ], [ "dʒo", "dʒua", "duin" ], [ "dʒo", "dʒua", "ʃundʒa" ], [ "dʒo", "dʒua", "niŋgu" ], [ "dʒo", "dʒua", "nadan" ], [ "dʒo", "dʒua", "dʒakun" ], [ "dʒo", "dʒua", "ujewun" ], [ "ilan", "dʒua" ] );

var KhitanLargeDays = new Array( "E0C9", "E22D", "E09A", "E0F9", "E107", "E06E", "E1C1", "E0C5", "E0C8", "E047", "E0C7", [ "E0C7", "E22D" ], [ "E0C7", "E09A" ], [ "E0C7", "E0F9" ], [ "E0C7", "E107" ], [ "E0C7", "E06E" ], [ "E0C7", "E1C1" ], [ "E0C7", "E0C5" ], [ "E0C7", "E0C8" ], [ "E0C7", "E047" ], "E0F6", [ "E0F6", "E22D" ], [ "E0F6", "E09A" ], [ "E0F6", "E0F9" ], [ "E0F6", "E107" ], [ "E0F6", "E06E" ], [ "E0F6", "E1C1" ], [ "E0F6", "E0C5" ], [ "E0F6", "E0C8" ], [ "E0F6", "E047" ], "E0B6" );
var KhitanSmallDays = new Array( "𘲺", "𘬣", "𘲝", "𘯙", "𘲂", "𘬦", "𘭬", "𘲧", "𘬌", "𘬪", "𘰯", [ "𘰯", "𘬣" ], [ "𘰯", "𘲝" ], [ "𘰯", "𘯙" ], [ "𘰯", "𘲂" ], [ "𘰯", "𘬦" ], [ "𘰯", "𘭬" ], [ "𘰯", "𘲧" ], [ "𘰯", "𘬌" ], [ "𘰯", "𘬪" ], "𘬂", [ "𘬂", "𘬣" ], [ "𘬂", "𘲝" ], [ "𘬂", "𘯙" ], [ "𘬂", "𘲂" ], [ "𘬂", "𘬦" ], [ "𘬂", "𘭬" ], [ "𘬂", "𘲧" ], [ "𘬂", "𘬌" ], [ "𘬂", "𘬪" ], "𘳀" );
var KhitanSmallDaysX = new Array( "day", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", [ "ten", "one" ], [ "ten", "two" ], [ "ten", "three" ], [ "ten", "four" ], [ "ten", "five" ], [ "ten", "six" ], [ "ten", "seven" ], [ "ten", "eight" ], [ "ten", "nine" ], "twenty", [ "twenty", "one" ], [ "twenty", "two" ], [ "twenty", "three" ], [ "twenty", "four" ], [ "twenty", "five" ], [ "twenty", "six" ], [ "twenty", "seven" ], [ "twenty", "eight" ], [ "twenty", "nine" ], "thirty" );
var TangutDays = new Array( "𗾞", "𘈩", "𗍫", "𘕕", "𗥃", "𗏁", "𗤁", "𗒹", "𘉋", "𗢭", "𗰗", [ "𗰗", "𘈩" ], [ "𗰗", "𗍫" ], [ "𗰗", "𘕕" ], [ "𗰗", "𗥃" ], [ "𗰗", "𗏁" ], [ "𗰗", "𗤁" ], [ "𗰗", "𗒹" ], [ "𗰗", "𘉋" ], [ "𗰗", "𗢭" ], [ "𗍫", "𗰗" ], [ "𗍫", "𗰗", "𘈩" ], [ "𗍫", "𗰗", "𗍫" ], [ "𗍫", "𗰗", "𘕕" ], [ "𗍫", "𗰗", "𗥃" ], [ "𗍫", "𗰗", "𗏁" ], [ "𗍫", "𗰗", "𗤁" ], [ "𗍫", "𗰗", "𗒹" ], [ "𗍫", "𗰗", "𘉋" ], [ "𗍫", "𗰗", "𗢭" ], [ "𘕕", "𗰗" ] );
var TangutDaysX = new Array( "njɨ̱", "lew", "njɨ̱", "sọ", "ljɨr", "ŋwə", "tśhjiw", "śjạ", "·jar", "gjɨ̱", "ɣạ", [ "ɣạ", "lew" ], [ "ɣạ", "njɨ̱" ], [ "ɣạ", "sọ" ], [ "ɣạ", "ljɨr" ], [ "ɣạ", "ŋwə" ], [ "ɣạ", "tśhjiw" ], [ "ɣạ", "śjạ" ], [ "ɣạ", "·jar" ], [ "ɣạ", "gjɨ̱" ], [ "njɨ̱", "ɣạ" ], [ "njɨ̱", "ɣạ", "lew" ], [ "njɨ̱", "ɣạ", "njɨ̱" ], [ "njɨ̱", "ɣạ", "sọ" ], [ "njɨ̱", "ɣạ", "ljɨr" ], [ "njɨ̱", "ɣạ", "ŋwə" ], [ "njɨ̱", "ɣạ", "tśhjiw" ], [ "njɨ̱", "ɣạ", "śjạ" ], [ "njɨ̱", "ɣạ", "·jar" ], [ "njɨ̱", "ɣạ", "gjɨ̱" ], [ "sọ", "ɣạ" ] );
var TangutDaysMiyake = new Array( "ny", "lew", "ny", "so", "lyr", "ngwy", "chhiw", "sha", "ar", "gy", "gha", [ "gha", "lew" ], [ "gha", "ny" ], [ "gha", "so" ], [ "gha", "lyr" ], [ "gha", "ngwy" ], [ "gha", "chhiw" ], [ "gha", "sha" ], [ "gha", "ar" ], [ "gha", "gy" ], [ "ny", "gha" ], [ "ny", "gha", "lew" ], [ "ny", "gha", "ny" ], [ "ny", "gha", "so" ], [ "ny", "gha", "lyr" ], [ "ny", "gha", "ngwy" ], [ "ny", "gha", "chhiw" ], [ "ny", "gha", "sha" ], [ "ny", "gha", "ar" ], [ "ny", "gha", "gy" ], [ "so", "gha" ] );

var EnglishNumbers = new Array( "head", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "twenty-one", "twenty-two", "twenty-three", "twenty-four", "twenty-five", "twenty-six", "twenty-seven", "twenty-eight", "twenty-nine", "thirty", "thirty-one" );

// Names for "year" in various languages
var EnglishYear = "year";
var ChineseYear = "年";
var ChineseYearX = "nián";
var OldMandarinYear = "ꡋꡠꡋ";
var OldMandarinYearX = "nen";
var ManchuYear = "ᠠᠨᡳᠶᠠ";
var ManchuYearX = "aniya";
var JurchenYear = "J178-04";
var JurchenYearX = "ania";
var MongolianYear = "ᠵᠢᠯ";
var MongolianYearX = "ǰil";
var MongolianPhagspaYear = "ꡆꡞꡙ";
var MongolianPhagspaYearX = "ǰil";
var KhitanLargeYear = "E018";
var KhitanSmallYear = "𘲐";
var KhitanSmallYearX = "{ai} = year";
var TangutYear = "𗤒";
var TangutYearX = "kjiw";
var TangutYearMiyake = "kew";

// Names for "month" in various languages
var ManchuMonthGenitive = "ᠪᡳᠶᠠᡳ";	// Genitive form (ManchuMonth[0] is nominative form)
var ManchuMonthGenitiveX = "biyai";
var MongolianMonthGenitive = "ᠰᠠᠷ᠎ᠠ ᠶᠢᠨ";	// Genitive form (MongolianMonth[0] is nominative form)
var MongolianMonthGenitiveX = "sara in";
var MongolianPhagspaMonthGenitive = "ꡕ ꡘ ꡗꡞꡋ";	// Genitive form (MongolianPhagspaMonth[0] is nominative form)
var MongolianPhagspaMonthGenitiveX = "za ra yin";

// Names for "hour" in various languages
var EnglishHour = "hour";
var ChineseHour = "時";
var ChineseHourX = "shí";
var OldMandarinHour = "ꡚꡞ";
var OldMandarinHourX = "ši";
var ManchuHour = "ᡝᡵᡳᠨ";
var ManchuHourX = "erin";		// Cognate to Jurchen 9540 əri(n) "season"
var JurchenHour = "J075-04";
var JurchenHourX = "fo";		// Cognate to Khitan po "time"
var MongolianHour = "ᠴᠠᠭ";
var MongolianHourX = "čaɣ";
var MongolianPhagspaHour = "ꡅꡢ";
var MongolianPhagspaHourX = "čʽaq";
var KhitanLargeHour = "E039";
var KhitanSmallHour = "𘮗";
var KhitanSmallHourX = "{po} = hour";
var TangutHour = "𘝨";
var TangutHourX = "zjọ";
var TangutHourMiyake = "zo";

// Names for "intercalary" in various languages
var EnglishIntercalaryMonth = "intercalary";
var ChineseIntercalaryMonth = "閏";
var ChineseIntercalaryMonthX = "rùn";
var OldMandarinIntercalaryMonth = "ꡔꡦꡟꡋ";
var OldMandarinIntercalaryMonthX = "žėun";
var ManchuIntercalaryMonth = "ᠠᠨᠠᡤᠠᠨ ᡳ";
var ManchuIntercalaryMonthX = "anagan-i";
var JurchenIntercalaryMonth = [ "J134-01", "J017-03" ];
var JurchenIntercalaryMonthX = [ "ala-", "-xa" ];
var MongolianIntercalaryMonth = "ᠱᠦᠨ";
var MongolianIntercalaryMonthX = "šün";	// from Uyghur šün from Chinese 閏; intercalary month is also called "saban sara"
var MongolianPhagspaIntercalaryMonth = "ꡚꡦꡟꡋ";
var MongolianPhagspaIntercalaryMonthX = "šėun";		// unattested
// 1080 was a leap year, but the Liao intercalary month was one month earlier than the Song intercalary month
// 元豐三年閏九月 (《宋史》卷十六)
// 大康六年閏八月 (《多罗里本郎君墓志铭》line 13)
var KhitanLargeIntercalaryMonth = [ "E0F4", "E0F5" ];
var KhitanSmallIntercalaryMonth = "𘮧𘲀𘯟";
var KhitanSmallIntercalaryMonthX = "{p.ul.uh} = leap";
var TangutIntercalaryMonth = "𘒹";
var TangutIntercalaryMonthX = "lhu";
var TangutIntercalaryMonthMiyake = "lhu";

// Alternate Manchu month and day names (currently not used by us)
var ManchuAltFirstMonth = "ᡨᠣᠪ";		// 1st lunar month is called aniya biya or tob biya (we use the former)
var ManchuAltFirstMonthX = "tob";
var ManchuAlternate15thDay = "ᠸᠠᠩᡤᠠ ᡳᠨᡝᠩᡤᡳ";		// Day of the full moon
var ManchuAlternate15thDayX = "wangga inenggi";
var Manchu1stMonth1stDay = "ᡧᠣᠩᡤᡝ ᡳᠨᡝᠩᡤᡳ";	// New year's day
var Manchu1stMonth1stDayX = "šongge inenggi";
var Manchu3rdMonth3rdDay = "ᡳᠯᠠᠩᡤᠠ ᡳᠨᡝᠩᡤᡳ";	// Double third
var Manchu3rdMonth3rdDayX = "ilangga inenggi";
var Manchu1stMonth16thDay = "ᠨᡳᠣᠯᡥᡠᠨ";		// End of the new year's festivities
var Manchu1stMonth16thDayX = "niolhun";
var Manchu5thMonth5thDay = "ᠰᡠᠨᠵᠠᠩᡤᠠ ᡳᠨᡝᠩᡤᡳ";	// Dragon Boat Festival 端午節
var Manchu5thMonth5thDayX = "sunjangga inenggi";
var Manchu7thMonth7thDay = "ᠨᠠᡩᠠᠩᡤᠠ ᡳᠨᡝᠩᡤᡳ";	// Double Seventh 乞巧節
var Manchu7thMonth7thDayX = "nadangga inenggi";
var Manchu12thMonth8thDay = "ᠵᠣᡵᡤᠣᠨ ᡳᠨᡝᠩᡤᡳ";	// Laba Festival 臘八節
var Manchu12thMonth8thDayX = "jorgon inenggi";

// Miscellaneous Manchu terms
var ManchuToday = "ᡝᠨᡝᠩᡤᡳ";
var ManchuTodayX = "enenggi";
var Manchu10Stems = "ᠵᡠᠸᠠᠨ ᠴᡳᡴᡨᡝᠨ";
var Manchu10StemsX = "juwan cikten";
var Manchu12Branches = "ᠵᡠᠸᠠᠨ ᠵᡠᠸᡝ ᡤᠠᡵᡤᠠᠨ";
var Manchu12BranchesX = "juwan juwe gargan";
var Manchu12YearCycle = "ᡝᡵᡤᡠᠸᡝᠨ";
var Manchu12YearCycleX = "erguwen";
var ManchuQuarterHour = "ᡴᡝᠮᡠ";
var ManchuQuarterHourX = "kemu";
var ManchuMinute = "ᡶᡠᠸᡝᠨ";
var ManchuMinuteX = "fuwen";
var ManchuSecond = "ᠮᡳᠶᠣᡵᡳ";
var ManchuSecondX = "miyori";

// Relative path for images
var ImagePath = "Images";			// Zodiac pictures
var JurchenPath = "Jurchen36";		// Jurchen character images
var KhitanLargePath = "KhitanLarge72";		// Khitan large script character images

var KhitanLargeImgWidth = 40;

// Manchu lunar months may also be represented as animal months from tiger to ox (one-based month index gets the corresponding animal index)
var ManchuAnimalMonthIndex = new Array( 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0, 1 );

// Maximum number of days in each Western month
var DaysPerMonth = new Array( 0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 );

// Index of animals for given hour
var HourIndex = new Array( 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12 );

// General time constants
var DaysPerYear = 365;
var MillisecsPerDay = 86400000;

// Returns true if this is a leap year
function IsLeapYear( GY )
{
	if ( ( ( GY % 4 ) > 0 ) || ( ( ( GY % 100 ) == 0 ) && ( ( GY % 400 ) > 0 ) ) )
	{
		return false;
	}

	return true;
}

// Returns the number of days in a given month for a given year
function DaysForMonth( GY, GM )
{
	var days = DaysPerMonth[GM];

	if ( ( GM == 2 ) && ( IsLeapYear( GY ) ) )
	{
		days++;
	}

	return days;
}

// Returns the number of days in a given year
function DaysForYear( GY )
{
	var days = DaysPerYear;

	if ( IsLeapYear( GY ) )
	{
		days++;
	}

	return days;
}

// Checks that the specified date is valid, and warns user if not
function IsValidDate( GY, GM, GD, GH )
{
	if ( ( GY < FirstYear ) || ( GY > LastYear ) )
	{
		alert( "Invalid date: year must be between " + FirstYear + " and " + LastYear + " inclusive" );
		return false;
	}

	// Disallow date greater then number of days in this month
	if ( GD > DaysForMonth( GY, GM ) )
	{
		if ( ( GM == 2 ) && ( GD == 29 ) )
		{
			alert( "Invalid date: " + EnglishSolarMonths[GM] + " " + GY + " does not have " + GD + " days" );
		}
		else
		{
			alert( "Invalid date: " + EnglishSolarMonths[GM] + " does not have " + GD + " days" );
		}
		return false;
	}

	if ( ( GH < 0 ) || ( GH > 23 ) )
	{
		alert( "Invalid time: hour must be between 0 and 23 inclusive" );
		return false;
	}

	return true;
}

// Returns the number of days between two Gregorian dates (i.e. returns 0 if the two dates are the same)
function GetDaysBetweenDates( GY1, GM1, GD1, GY2, GM2, GD2 )
{
	var days = 0;

	for ( y = GY1; y < GY2; y++ )
	{
		if ( y == GY1 )
		{
			days += ( DaysForMonth( GY1, GM1 ) - GD1 );

			for ( m = ( GM1 + 1 ); m <= 12; m++ )
			{
				days += DaysForMonth( y, m );
			}
		}
		else
		{
			days += DaysForYear( y );
		}
	}

	var start_month = 1;

	if ( GY1 == GY2 )
	{
		start_month = GM1;

		if ( GM1 < GM2 )
		{
			start_month++;
			days += ( DaysForMonth( GY1, GM1 ) - GD1 );
		}
	}

	for ( m = start_month; m < GM2; m++ )
	{
		days += DaysForMonth( GY2, m );
	}
	
	if ( ( GY1 == GY2 ) && ( GM1 == GM2 ) )
	{
		days += ( GD2 - GD1 );
	}
	else
	{
		days += GD2;
	}

	return days;
}

// Offsets the provided Gregorian date by the specified number of days
function AdjustDate( GY, GM, GD, days )
{
	var new_date = new Array( 0, 0, 0 );

	while ( days > 0 )
	{
		GD++;

		if ( GD > DaysForMonth( GY, GM ) )
		{
			GD = 1;
			GM++;

			if ( GM > 12 )
			{
				GM = 1;
				GY++;
			}
		}

		days--;
	}

	while ( days < 0 )
	{
		GD--;

		if ( GD == 0 )
		{
			GM--;

			if ( GM == 0 )
			{
				GM = 12;
				GY--;
			}

			GD = DaysForMonth( GY, GM );
		}

		days++;
	}

	new_date[0] = GY;
	new_date[1] = GM;
	new_date[2] = GD;

	return new_date;
}

// Returns the zero-based heavenly stem and earthly branch indices for a given zero-based cyclical index (0..59)
function GetStemAndBranch( index )
{
	var stem_and_branch = new Array( 0, 0 );

	stem_and_branch[0] = ( index % 10 );
	stem_and_branch[1] = ( index % 12 );

	return stem_and_branch;
}

// Returns the heavenly stem and earthly branch for the given cyclical number
function EnglishCyclicalTerm( num )
{
	return ( ChineseStemsX[num%10] + ChineseBranchesX[num%12] );
}

function ChineseCyclicalTerm( num )
{
	return ( ChineseStems[num%10] + ChineseBranches[num%12] );
}

function ManchuCyclicalTerm( num )
{
	return ( ManchuStems[num%10] + " " + ManchuAnimals[num%12] );
}

function ManchuCyclicalTermX( num )
{
	return ( ManchuStemsX[num%10] + " " + ManchuAnimalsX[num%12] );
}

function OldMandarinCyclicalTerm( num )
{
	return ( OldMandarinStems[num%10] + " " + OldMandarinBranches[num%12] );
}

function OldMandarinCyclicalTermX( num )
{
	return ( OldMandarinStemsX[num%10] + " " + OldMandarinBranchesX[num%12] );
}

function MongolianPhagspaCyclicalTerm( num )
{
	return ( MongolianPhagspaStems[num%10] + " " + MongolianPhagspaAnimals[num%12] );
}

function MongolianPhagspaCyclicalTermX( num )
{
	return ( MongolianPhagspaStemsX[num%10] + " " + MongolianPhagspaAnimalsX[num%12] );
}

function JurchenCyclicalTerm( num, unit, unitx )
{
	var idx1 = Math.floor( ( num % 10 ) / 2 );
	var idx2 = ( num%12 );

	var cycle = GetImage( JurchenPath, JurchenColours[idx1][0], "png", JurchenColoursX[idx1][0] );
	cycle += GetImage( JurchenPath, JurchenColours[idx1][1], "png", JurchenColoursX[idx1][1] );

	if ( ( idx2 == 2 ) || ( idx2 == 3 ) || ( idx2 == 7 ) || ( idx2 == 9 ) || ( idx2 == 11 ) )
	{
		cycle += GetImage( JurchenPath, JurchenAnimals[idx2], "png", JurchenAnimalsX[idx2] );
	}
	else
	{
		cycle += GetImage( JurchenPath, JurchenAnimals[idx2][0], "png", JurchenAnimalsX[idx2][0] );
		cycle += GetImage( JurchenPath, JurchenAnimals[idx2][1], "png", JurchenAnimalsX[idx2][1] );
	}

	cycle += GetImage( JurchenPath, unit, "png", unitx );

	return cycle;
}

function JurchenMonth( LM, leap )
{
	var month = "";

	if ( leap == true )
	{
		month += GetImage( JurchenPath, JurchenIntercalaryMonth[0], "png", JurchenIntercalaryMonthX[0] );
		month += GetImage( JurchenPath, JurchenIntercalaryMonth[1], "png", JurchenIntercalaryMonthX[1] );
	}

	if ( LM < 11 )
	{
		month += GetImage( JurchenPath, JurchenMonths[LM], "png", JurchenMonthsX[LM] );
	}
	else
	{
		month += GetImage( JurchenPath, JurchenMonths[LM][0], "png", JurchenMonthsX[LM][0] );
		month += GetImage( JurchenPath, JurchenMonths[LM][1], "png", JurchenMonthsX[LM][1] );
	}

	month += GetImage( JurchenPath, JurchenMonths[0], "png", JurchenMonthsX[0] );

	return month;
}

function JurchenDayJin( LD )
{
	var day = "";

	if ( ( LD < 21 ) || ( LD == 30 ) )
	{
		day += GetImage( JurchenPath, JurchenDaysJin[LD], "png", JurchenDaysJinX[LD] );
	}
	else
	{
		day += GetImage( JurchenPath, JurchenDaysJin[LD][0], "png", JurchenDaysJinX[LD][0] );
		day += GetImage( JurchenPath, JurchenDaysJin[LD][1], "png", JurchenDaysJinX[LD][1] );
	}

	day += GetImage( JurchenPath, JurchenDaysJin[0], "png", JurchenDaysJinX[0] );

	return day;
}

function JurchenDayMing( LD )
{
	var day = "";

	if ( LD < 2 )
	{
		day += GetImage( JurchenPath, JurchenDaysMing[LD], "png", JurchenDaysMingX[LD] );
	}
	else if ( ( LD < 21 ) || ( LD == 30 ) )
	{
		day += GetImage( JurchenPath, JurchenDaysMing[LD][0], "png", JurchenDaysMingX[LD][0] );
		day += GetImage( JurchenPath, JurchenDaysMing[LD][1], "png", JurchenDaysMingX[LD][1] );
	}
	else
	{
		day += GetImage( JurchenPath, JurchenDaysMing[LD][0], "png", JurchenDaysMingX[LD][0] );
		day += GetImage( JurchenPath, JurchenDaysMing[LD][1], "png", JurchenDaysMingX[LD][1] );
		day += GetImage( JurchenPath, JurchenDaysMing[LD][2], "png", JurchenDaysMingX[LD][2] );
	}

	day += GetImage( JurchenPath, JurchenDaysMing[0], "png", JurchenDaysMingX[0] );

	return day;
}

function KhitanLargeCyclicalTerm( num, unit, unitx )
{
	var idx1 = Math.floor( ( num % 10 ) / 2 );
	var idx2 = ( num%12 );

	var cycle = GetImage( KhitanLargePath, KhitanLargeColours[idx1], "png", EnglishColours[idx1], KhitanLargeImgWidth );

	if ( ( idx2 == 3 ) || ( idx2 == 5 ) || ( idx2 == 8 ) )
	{
		cycle += GetImage( KhitanLargePath, KhitanLargeAnimals[idx2][0], "png", EnglishAnimals[idx2], KhitanLargeImgWidth );
		cycle += GetImage( KhitanLargePath, KhitanLargeAnimals[idx2][1], "png", EnglishAnimals[idx2], KhitanLargeImgWidth );
	}
	else
	{
		cycle += GetImage( KhitanLargePath, KhitanLargeAnimals[idx2], "png", EnglishAnimals[idx2], KhitanLargeImgWidth );
	}

	cycle += GetImage( KhitanLargePath, unit, "png", unitx, KhitanLargeImgWidth );

	return cycle;
}

function KhitanLargeMonth( LM, leap )
{
	var month = "";

	if ( leap == true )
	{
		month += GetImage( KhitanLargePath, KhitanLargeIntercalaryMonth[0], "png", EnglishIntercalaryMonth, KhitanLargeImgWidth );
		month += GetImage( KhitanLargePath, KhitanLargeIntercalaryMonth[1], "png", EnglishIntercalaryMonth, KhitanLargeImgWidth );
	}

	if ( LM == 1 )
	{
		month += GetImage( KhitanLargePath, KhitanLargeMonths[LM], "png", EnglishNumbers[0], KhitanLargeImgWidth );
	}
	else if ( LM < 11 )
	{
		month += GetImage( KhitanLargePath, KhitanLargeMonths[LM], "png", EnglishNumbers[LM], KhitanLargeImgWidth );
	}
	else
	{
		month += GetImage( KhitanLargePath, KhitanLargeMonths[LM][0], "png", EnglishNumbers[10], KhitanLargeImgWidth );
		month += GetImage( KhitanLargePath, KhitanLargeMonths[LM][1], "png", EnglishNumbers[LM-10], KhitanLargeImgWidth );
	}

	month += GetImage( KhitanLargePath, KhitanLargeMonths[0], "png", EnglishMonths[0], KhitanLargeImgWidth );

	return month;
}

function KhitanLargeDay( LD )
{
	var day = "";

	if ( ( LD < 11 ) || ( LD == 20 ) || ( LD == 30 ) )
	{
		day += GetImage( KhitanLargePath, KhitanLargeDays[LD], "png", EnglishNumbers[LD], KhitanLargeImgWidth );
	}
	else
	{
		day += GetImage( KhitanLargePath, KhitanLargeDays[LD][0], "png", EnglishNumbers[10], KhitanLargeImgWidth );
		day += GetImage( KhitanLargePath, KhitanLargeDays[LD][1], "png", EnglishNumbers[LD-10], KhitanLargeImgWidth );
	}

	day += GetImage( KhitanLargePath, KhitanLargeDays[0], "png", EnglishDays[0], KhitanLargeImgWidth );

	return day;
}

function KhitanSmallCyclicalTerm( num, unit, unitx )
{
	var idx1 = Math.floor( ( num % 10 ) / 2 );
	var idx2 = ( num%12 );

	var cycle = GetKhitanSmallTag( KhitanSmallColours[idx1][0], KhitanSmallColoursX[idx1][0] );

	cycle += GetKhitanSmallTag( KhitanSmallAnimals[idx2], KhitanSmallAnimalsX[idx2] );

	cycle += GetKhitanSmallTag( unit, unitx );

	return cycle;
}

function KhitanSmallMonth( LM, leap )
{
	var month = "";

	if ( leap == true )
	{
		month += GetKhitanSmallTag( KhitanSmallIntercalaryMonth, KhitanSmallIntercalaryMonthX );
	}

	if ( LM < 11 )
	{
		month += GetKhitanSmallTag( KhitanSmallMonths[LM], KhitanSmallMonthsX[LM] );
	}
	else
	{
		month += GetKhitanSmallTag( KhitanSmallMonths[LM][0], KhitanSmallMonthsX[LM][0] );
		month += GetKhitanSmallTag( KhitanSmallMonths[LM][1], KhitanSmallMonthsX[LM][1] );
	}

	month += GetKhitanSmallTag( KhitanSmallMonths[0], KhitanSmallMonthsX[0] );

	return month;
}

function KhitanSmallDay( LD )
{
	var day = "";

	if ( ( LD < 11 ) || ( LD == 20 ) || ( LD == 30 ) )
	{
		day += GetKhitanSmallTag( KhitanSmallDays[LD], KhitanSmallDaysX[LD] );
	}
	else
	{
		day += GetKhitanSmallTag( KhitanSmallDays[LD][0], KhitanSmallDaysX[LD][0] );
		day += GetKhitanSmallTag( KhitanSmallDays[LD][1], KhitanSmallDaysX[LD][1] );
	}

	day += GetKhitanSmallTag( KhitanSmallDays[0], KhitanSmallDaysX[0] );

	return day;
}

function TangutCyclicalTerm( num, unit, unitx )
{
	var cycle = GetTangutTag( TangutStems[num%10], TangutStemsMiyake[num%10] );
	cycle += GetTangutTag( TangutAnimals[num%12], TangutAnimalsMiyake[num%12] );
	cycle += GetTangutTag( unit, unitx );
	return cycle;
}

function TangutMonth( LM, leap )
{
	var month = "";

	if ( leap == true )
	{
		month += GetTangutTag( TangutIntercalaryMonth, TangutIntercalaryMonthMiyake );
	}

	if ( LM < 11 )
	{
		month += GetTangutTag( TangutMonths[LM], TangutMonthsMiyake[LM] );
	}
	else
	{
		month += GetTangutTag( TangutMonths[LM][0], TangutMonthsMiyake[LM][0] );
		month += GetTangutTag( TangutMonths[LM][1], TangutMonthsMiyake[LM][1] );
	}

	month += GetTangutTag( TangutMonths[0], TangutMonthsMiyake[0] );

	return month;
}

function TangutDay( LD )
{
	var day = "";

	if ( LD < 11 )
	{
		day += GetTangutTag( TangutDays[LD], TangutDaysMiyake[LD] );
	}
	else if ( ( LD < 21 ) || ( LD == 30 ) )
	{
		day += GetTangutTag( TangutDays[LD][0], TangutDaysMiyake[LD][0] );
		day += GetTangutTag( TangutDays[LD][1], TangutDaysMiyake[LD][1] );
	}
	else
	{
		day += GetTangutTag( TangutDays[LD][0], TangutDaysMiyake[LD][0] );
		day += GetTangutTag( TangutDays[LD][1], TangutDaysMiyake[LD][1] );
		day += GetTangutTag( TangutDays[LD][2], TangutDaysMiyake[LD][2] );
	}

	day += GetTangutTag( TangutDays[0], TangutDaysMiyake[0] );

	return day;
}

// Returns the zodiacal terms for the given cyclical number
function EnglishZodiacalTerm( num )
{
	return ( EnglishElements[Math.floor( ( num % 10 ) / 2 )] + " " + EnglishAnimals[num%12] );
}

function ChineseZodiacalTerm( num )
{
	return ( ChineseElements[Math.floor( ( num % 10 ) / 2 )] + ChineseAnimals[num%12] );
}

// Returns the zero-based cyclical year index for the given Gregorian date
function GetYearCycle( GY, GM, GD )
{
	var year = 0;

	for ( i = LunarMonthIndexForYear[GY-FirstYear]; LunarMonths[i][2] <= GY; i++ )
	{
		if ( ( GY < LunarMonths[i+1][2] ) || ( ( GM == LunarMonths[i+1][3] ) && ( GD < LunarMonths[i+1][4] ) ) || ( GM < LunarMonths[i+1][3] ) )
		{
			year = ( BaseCyclicalYear + LunarMonths[i][0] );
			break;
		}
	}

	return year;
}

// Returns the zero-based cyclical month index for the given Gregorian date
function GetMonthCycle( GY, GM, GD )
{
	var year = ( GY - FirstYear );
	var month = ( BaseCyclicalMonth + ( year * 12 ) + ( GM - 1 ) );
	var index = ( ( GM - 1 ) * 2 );

	if ( GD > SolarTerms[year][index] )
	{
		month++;
	}

	return month;
}

// Returns the zero-based cyclical day index for the given Gregorian date
function GetDayCycle( GY, GM, GD )
{
	var index = CyclicalDayFor1901;
	var year = 1901;

	if ( GY >= 2000 )
	{
		index = CyclicalDayFor2000;
		year = 2000;
	}

	index += GetDaysBetweenDates( year, 1, 1, GY, GM, GD );

	index %= 60;

	return index;
}

// Returns the zero-based cyclical hour index for the given Gregorian date and time
function GetHourCycle( CD, GH )
{
	return ( ( ( CD % 5 ) * 12 ) + HourIndex[GH] );
}

// Returns the zero-based day of the week index for the specified Gregorian date
function DayOfWeek( GY, GM, GD )
{
	var index = DayOfWeekFor1901;
	var year = 1901;

	if ( GY >= 2000 )
	{
		index = DayOfWeekFor2000;
		year = 2000;
	}

	index += GetDaysBetweenDates( year, 1, 1, GY, GM, GD );

	index %= 7;

	return index;
}

// Returns the corresponding lunar year, month and day for the Gregorian date
function GetLunarDate( GY, GM, GD )
{
	// Lunar date info: year index, month number, day number, and intercalary month flag
	var lunar_date = new Array( 0, 0, 0, 0 );

	for ( i = LunarMonthIndexForYear[GY-FirstYear]; LunarMonths[i][2] <= GY; i++ )
	{
		if ( ( GY < LunarMonths[i+1][2] ) || ( ( GM == LunarMonths[i+1][3] ) && ( GD < LunarMonths[i+1][4] ) ) || ( GM < LunarMonths[i+1][3] ) )
		{
			// Fill lunar year index, month and day
			lunar_date[0] = ( BaseCyclicalYear + LunarMonths[i][0] );
			lunar_date[1] = LunarMonths[i][1];

			// Deal with intercalary months
			if ( lunar_date[1] == 0 )
			{
				lunar_date[1] = LunarMonths[i-1][1];
				lunar_date[3] = 1;
			}

			lunar_date[2] = 1;
			lunar_date[2] += GetDaysBetweenDates( LunarMonths[i][2], LunarMonths[i][3], LunarMonths[i][4], GY, GM, GD );

			break;
		}
	}

	return lunar_date;
}

// Returns the solar term index if the date is a solar term, otherwise returns -1
function IsSolarTerm( GY, GM, GD )
{
	var year_index = ( GY - FirstYear );
	var month_index1 = ( ( GM - 1 ) * 2 );
	var month_index2 = ( month_index1 + 1 );

	if ( SolarTerms[year_index][month_index1] == GD )
	{
		return month_index1;
	}

	if ( SolarTerms[year_index][month_index2] == GD )
	{
		return month_index2;
	}

	return -1;
}

// Returns an html img tag for the specified directory, filename, extension and tooltip
function GetImage( dir, file, ext, tooltip, width )
{
	var img = "<img src='" + dir + "/" + file + "." + ext + "' title='" + tooltip + "' alt=''";

	if ( width !== undefined )
	{
		img += " width='" + width + "px'";
	}

	img += " />";

	return img;
}

// Returns an html span tag for the specified Tangut character and tooltip
function GetTangutTag( char, tooltip )
{
	var tag = "<span title='" + tooltip + "'>" + char + "</span>";
	return tag;
}

// Returns an html span tag for the specified Khitan Small Script text and tooltip
function GetKhitanSmallTag( text, tooltip )
{
	var tag = "<span title='" + tooltip + "'>" + text + "</span>";
	return tag;
}

// Gets the date to use from the web page (returns year as zero if invalid date)
function GetDateToUse( offset )
{
	var yeardrop = document.getElementById( "yeardrop" );
	var monthdrop = document.getElementById( "monthdrop" );
	var daydrop = document.getElementById( "daydrop" );
	var hourdrop = document.getElementById( "hourdrop" );

	var now = new Date();
	var GY = ( FirstYear + yeardrop.selectedIndex );
	var GM = ( monthdrop.selectedIndex + 1 );
	var GD = ( daydrop.selectedIndex + 1 );
	var GH = hourdrop.selectedIndex;

	if ( offset != 0 )
	{
		var adjusted_date = AdjustDate( GY, GM, GD, offset );
		GY = adjusted_date[0];
		GM = adjusted_date[1];
		GD = adjusted_date[2];
	}

	if ( ! IsValidDate( GY, GM, GD, GH ) )
	{
		GY = 0;
		GM = 0;
		GD = 0;
		GH = 0;
	}

	return [GY, GM, GD, GH];
}

// Fills the date form with the specified date
function FillDateForm( GY, GM, GD, GH )
{
	var yeardrop = document.getElementById( "yeardrop" );
	var monthdrop = document.getElementById( "monthdrop" );
	var daydrop = document.getElementById( "daydrop" );
	var hourdrop = document.getElementById( "hourdrop" );

	if ( yeardrop.options[0].text == "" )
	{
		for ( y = FirstYear; y <= LastYear; y++ )
		{
			AddOptionToDropdownBox( yeardrop, y, y, ( y - FirstYear ) );
		}
	}
	yeardrop.options[GY-FirstYear].selected = true;

	if ( monthdrop.options[0].text == "" )
	{
		for ( m = 1; m <= 12; m++ )
		{
			AddOptionToDropdownBox( monthdrop, m, m, ( m - 1 ) );
		}
	}
	monthdrop.options[GM-1].selected = true;

	if ( daydrop.options[0].text == "" )
	{
		for ( d = 1; d <= 31; d++ )
		{
			AddOptionToDropdownBox( daydrop, d, d, ( d - 1 ) );
		}
	}
	daydrop.options[GD-1].selected = true;

	if ( hourdrop.options[0].text == "" )
	{
		for ( h = 0; h < 24; h++ )
		{
			AddOptionToDropdownBox( hourdrop, h, h, h );
		}
	}
	hourdrop.options[GH].selected = true;
}

function AddOptionToDropdownBox( box, text, value, index )
{
	if ( index == 0 )
	{
		box.options[0].text = text;
		box.options[0].value = value;
	}
	else
	{
		var optn = document.createElement( "option" );
		optn.text = text;
		optn.value = value;
		box.options.add( optn );
	}
}

// Sets the Manchu data for the specified Gregorian date
// GY (Gregorian Year) = 1901..2100
// GM (Gregorian Month) = 1..12 for January..December
// GD (Gregorian Day) = 1..31
// GH (Gregorian Hour) = 0..23
function SetManchuDate( GY, GM, GD, GH )
{
	var lunar_date = GetLunarDate( GY, GM, GD );
	var LY = lunar_date[0];
	var LM = lunar_date[1];
	var LD = lunar_date[2];

	var year_man1 = ManchuCyclicalTerm( LY ) + " " + ManchuYear;
	var year_man2 = ManchuCyclicalTermX( LY ) + " " + ManchuYearX;
	var year_chi = ChineseCyclicalTerm( LY ) + ChineseYear;
	var year_eng = EnglishCyclicalTerm( LY ) + " " + EnglishYear;

	var month_man1 = "";
	var month_man2 = "";
	var month_chi = "";
	var month_eng = "";

	if ( lunar_date[3] == 1 )
	{
		month_man1 = ManchuIntercalaryMonth + ManchuMonths[LM] + " " + ManchuMonthGenitive;
		month_man2 = ManchuIntercalaryMonthX + " " + ManchuMonthsX[LM] + " " + ManchuMonthGenitiveX;
		month_chi = ChineseIntercalaryMonth + ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishIntercalaryMonth + " " + EnglishMonths[LM] + " " + EnglishMonths[0];
	}
	else
	{
		month_man1 = ManchuMonths[LM] + " " + ManchuMonthGenitive;
		month_man2 = ManchuMonthsX[LM] + " " + ManchuMonthGenitiveX;
		month_chi = ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishMonths[LM] + " " + EnglishMonths[0];
	}

	var day_man1 = ManchuDays[LD] + " " + ManchuDays[0];
	var day_man2 = ManchuDaysX[LD] + " " + ManchuDaysX[0];
	var day_chi = ChineseDays[LD];
	var day_eng = EnglishDays[LD] + " " + EnglishDays[0];

	var solarterm_man = "";
	var solarterm_chi = "";

	var solarterm_index = IsSolarTerm( GY, GM, GD );

	if ( solarterm_index != -1 )
	{
		solarterm_man = "<span class='mong tblr vbig' title='" + ManchuSolarTermsX[solarterm_index] + "'>" + ManchuSolarTerms[solarterm_index] + "</span>";
		solarterm_chi = " 〖<span title='" + EnglishSolarTerms[solarterm_index] + "'>" + ChineseSolarTerms[solarterm_index] + "</span>〗";
	}

	var CM = GetMonthCycle( GY, GM, GD );
	var CD = GetDayCycle( GY, GM, GD );
	var CH = GetHourCycle( CD, GH );

	var date_chi = year_chi + ChineseCyclicalTerm( CM ) + ChineseMonths[0] + ChineseCyclicalTerm( CD ) + ChineseDays[0] + ChineseCyclicalTerm( CH ) + ChineseHour;
	var date_eng = EnglishZodiacalTerm( LY ) + " " + EnglishYear + " " + EnglishZodiacalTerm( CM ) + " " + EnglishMonths[0] + " " + EnglishZodiacalTerm( CD ) + " " + EnglishDays[0] + " " + EnglishZodiacalTerm( CH ) + " " + EnglishHour;

	var monthcycle_man1 = ManchuCyclicalTerm( CM ) + " " + ManchuMonths[0];
	var monthcycle_man2 = ManchuCyclicalTermX( CM ) + " " + ManchuMonthsX[0];

	var daycycle_man1 = ManchuCyclicalTerm( CD ) + " " + ManchuDays[0];
	var daycycle_man2 = ManchuCyclicalTermX( CD ) + " " + ManchuDaysX[0];

	var hourcycle_man1 = ManchuCyclicalTerm( CH ) + " " + ManchuHour;
	var hourcycle_man2 = ManchuCyclicalTermX( CH ) + " " + ManchuHourX;

	var yearanimal = ( LY % 12 );
	var monthanimal = ( CM % 12 );
	var dayanimal = ( CD % 12 );
	var houranimal = HourIndex[GH];

	if ( houranimal == 12 )
	{
		houranimal = 0;
	}

	SetEnglishDate( "Manchu", GY, GM, GD, GH );

	document.getElementById( "manchu_date" ).innerHTML = "<span class='mong tblr vbig' title='" + year_man2 + " " + month_man2 + " " + day_man2 + "'>" + year_man1 + " " + month_man1 + " " + day_man1 + "</span>";
	document.getElementById( "manchu_solarterm" ).innerHTML = solarterm_man;
	document.getElementById( "chinese_date" ).innerHTML = "<span title='" + year_eng + " " + month_eng + " " + day_eng + "'>" + year_chi + month_chi + day_chi + "</span> 【<span title='" + date_eng + "'>" + date_chi + "</span>】" + solarterm_chi;

	document.getElementById( "manchu_year" ).innerHTML = "<span class='mong tblr vbig' title='" + year_man2 + "'>" + year_man1 + "</span>";
	document.getElementById( "manchu_month" ).innerHTML = "<span class='mong tblr vbig' title='" + monthcycle_man2 + "'>" + monthcycle_man1 + "</span>";
	document.getElementById( "manchu_day" ).innerHTML = "<span class='mong tblr vbig' title='" + daycycle_man2 + "'>" + daycycle_man1 + "</span>";
	document.getElementById( "manchu_hour" ).innerHTML = "<span class='mong tblr vbig' title='" + hourcycle_man2 + "'>" + hourcycle_man1 + "</span>";

	document.getElementById( "year_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[yearanimal], "jpg", "Year of the " + EnglishAnimals[yearanimal] );
	document.getElementById( "month_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[monthanimal], "jpg", "Month of the " + EnglishAnimals[monthanimal] );
	document.getElementById( "day_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[dayanimal], "jpg", "Day of the " + EnglishAnimals[dayanimal] );
	document.getElementById( "hour_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[houranimal], "jpg", "Hour of the " + EnglishAnimals[houranimal] );
}

// Called to set Manchu data for today's date
function LoadManchuData()
{
	var date = GetInitialDate();
	SetManchuDate( date["year"], date["month"], date["day"], date["hour"] );
	FillDateForm( date["year"], date["month"], date["day"], date["hour"] );
}

// Called to set Manchu data for a particular date specified on the page
function LoadManchuDataForDate( offset )
{
	var date = GetDateToUse( offset );

	if ( date[0] != 0 )
	{
		SetManchuDate( date[0], date[1], date[2], date[3] );

		if ( offset != 0 )
		{
			FillDateForm( date[0], date[1], date[2], date[3] );
		}
	}
}

// Sets the Old Mandarin (Phags-pa) data for the specified Gregorian date
// GY (Gregorian Year) = 1901..2100
// GM (Gregorian Month) = 1..12 for January..December
// GD (Gregorian Day) = 1..31
// GH (Gregorian Hour) = 0..23
function SetOldMandarinDate( GY, GM, GD, GH )
{
	var lunar_date = GetLunarDate( GY, GM, GD );
	var LY = lunar_date[0];
	var LM = lunar_date[1];
	var LD = lunar_date[2];

	var year_phags1 = OldMandarinCyclicalTerm( LY ) + " " + OldMandarinYear;
	var year_phags2 = OldMandarinCyclicalTermX( LY ) + " " + OldMandarinYearX;
	var year_chi = ChineseCyclicalTerm( LY ) + ChineseYear;
	var year_eng = EnglishCyclicalTerm( LY ) + " " + EnglishYear;

	var month_phags1 = "";
	var month_phags2 = "";
	var month_chi = "";
	var month_eng = "";

	if ( lunar_date[3] == 1 )
	{
		month_phags1 = OldMandarinIntercalaryMonth + " " + OldMandarinMonths[LM] + " " + OldMandarinMonths[0];
		month_phags2 = OldMandarinIntercalaryMonthX + " " + OldMandarinMonthsX[LM] + " " + OldMandarinMonthsX[0];
		month_chi = ChineseIntercalaryMonth + ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishIntercalaryMonth + " " + EnglishMonths[LM] + " " + EnglishMonths[0];
	}
	else
	{
		month_phags1 = OldMandarinMonths[LM] + " " + OldMandarinMonths[0];
		month_phags2 = OldMandarinMonthsX[LM] + " " + OldMandarinMonthsX[0];
		month_chi = ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishMonths[LM] + " " + EnglishMonths[0];
	}

	var day_phags1 = OldMandarinDays[LD] + " " + OldMandarinDays[0];
	var day_phags2 = OldMandarinDaysX[LD] + " " + OldMandarinDaysX[0];
	var day_chi = ChineseDays[LD];
	var day_eng = EnglishDays[LD] + " " + EnglishDays[0];

	var solarterm_phags = "";
	var solarterm_chi = "";

	var solarterm_index = IsSolarTerm( GY, GM, GD );

	if ( solarterm_index != -1 )
	{
		solarterm_phags = "<span class='phags tblr vbig' title='" + OldMandarinSolarTermsX[solarterm_index] + "'>" + OldMandarinSolarTerms[solarterm_index] + "</span>";
		solarterm_chi = " 〖<span title='" + EnglishSolarTerms[solarterm_index] + "'>" + ChineseSolarTerms[solarterm_index] + "</span>〗";
	}

	var CM = GetMonthCycle( GY, GM, GD );
	var CD = GetDayCycle( GY, GM, GD );
	var CH = GetHourCycle( CD, GH );

	var date_chi = year_chi + ChineseCyclicalTerm( CM ) + ChineseMonths[0] + ChineseCyclicalTerm( CD ) + ChineseDays[0] + ChineseCyclicalTerm( CH ) + ChineseHour;
	var date_eng = EnglishZodiacalTerm( LY ) + " " + EnglishYear + " " + EnglishZodiacalTerm( CM ) + " " + EnglishMonths[0] + " " + EnglishZodiacalTerm( CD ) + " " + EnglishDays[0] + " " + EnglishZodiacalTerm( CH ) + " " + EnglishHour;

	var monthcycle_phags1 = OldMandarinCyclicalTerm( CM ) + " " + OldMandarinMonths[0];
	var monthcycle_phags2 = OldMandarinCyclicalTermX( CM ) + " " + OldMandarinMonthsX[0];

	var daycycle_phags1 = OldMandarinCyclicalTerm( CD ) + " " + OldMandarinDays[0];
	var daycycle_phags2 = OldMandarinCyclicalTermX( CD ) + " " + OldMandarinDaysX[0];

	var hourcycle_phags1 = OldMandarinCyclicalTerm( CH ) + " " + OldMandarinHour;
	var hourcycle_phags2 = OldMandarinCyclicalTermX( CH ) + " " + OldMandarinHourX;

	var yearanimal = ( LY % 12 );
	var monthanimal = ( CM % 12 );
	var dayanimal = ( CD % 12 );
	var houranimal = HourIndex[GH];

	if ( houranimal == 12 )
	{
		houranimal = 0;
	}

	SetEnglishDate( "OldMandarin", GY, GM, GD, GH );

	document.getElementById( "phags_date" ).innerHTML = "<span class='phags tblr big' title='" + year_phags2 + " " + month_phags2 + " " + day_phags2 + "'>" + year_phags1 + " " + month_phags1 + " " + day_phags1 + "</span>";
	document.getElementById( "phags_solarterm" ).innerHTML = solarterm_phags;
	document.getElementById( "chinese_date" ).innerHTML = "<span title='" + year_eng + " " + month_eng + " " + day_eng + "'>" + year_chi + month_chi + day_chi + "</span> 【<span title='" + date_eng + "'>" + date_chi + "</span>】" + solarterm_chi;

	document.getElementById( "phags_year" ).innerHTML = "<span class='phags tblr big' title='" + year_phags2 + "'>" + year_phags1 + "</span>";
	document.getElementById( "phags_month" ).innerHTML = "<span class='phags tblr big' title='" + monthcycle_phags2 + "'>" + monthcycle_phags1 + "</span>";
	document.getElementById( "phags_day" ).innerHTML = "<span class='phags tblr big' title='" + daycycle_phags2 + "'>" + daycycle_phags1 + "</span>";
	document.getElementById( "phags_hour" ).innerHTML = "<span class='phags tblr big' title='" + hourcycle_phags2 + "'>" + hourcycle_phags1 + "</span>";

	document.getElementById( "year_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[yearanimal], "jpg", "Year of the " + EnglishAnimals[yearanimal] );
	document.getElementById( "month_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[monthanimal], "jpg", "Month of the " + EnglishAnimals[monthanimal] );
	document.getElementById( "day_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[dayanimal], "jpg", "Day of the " + EnglishAnimals[dayanimal] );
	document.getElementById( "hour_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[houranimal], "jpg", "Hour of the " + EnglishAnimals[houranimal] );
}

// Called to set Old Mandarin (Phags-pa) data for today's date
function LoadOldMandarinData()
{
	var date = GetInitialDate();
	SetOldMandarinDate( date["year"], date["month"], date["day"], date["hour"] );
	FillDateForm( date["year"], date["month"], date["day"], date["hour"] );
}

// Called to set Old Mandarin (Phags-pa) data for a particular date specified on the page
function LoadOldMandarinDataForDate( offset )
{
	var date = GetDateToUse( offset );

	if ( date[0] != 0 )
	{
		SetOldMandarinDate( date[0], date[1], date[2], date[3] );

		if ( offset != 0 )
		{
			FillDateForm( date[0], date[1], date[2], date[3] );
		}
	}
}

// Sets the Middle Mongolian (Phags-pa) data for the specified Gregorian date
// GY (Gregorian Year) = 1901..2100
// GM (Gregorian Month) = 1..12 for January..December
// GD (Gregorian Day) = 1..31
// GH (Gregorian Hour) = 0..23
function SetMiddleMongolianDate( GY, GM, GD, GH )
{
	var lunar_date = GetLunarDate( GY, GM, GD );
	var LY = lunar_date[0];
	var LM = lunar_date[1];
	var LD = lunar_date[2];

	var year_phags1 = MongolianPhagspaCyclicalTerm( LY ) + " " + MongolianPhagspaYear;
	var year_phags2 = MongolianPhagspaCyclicalTermX( LY ) + " " + MongolianPhagspaYearX;
	var year_chi = ChineseCyclicalTerm( LY ) + ChineseYear;
	var year_eng = EnglishCyclicalTerm( LY ) + " " + EnglishYear;

	var month_phags1 = "";
	var month_phags2 = "";
	var month_chi = "";
	var month_eng = "";

	if ( lunar_date[3] == 1 )
	{
		// I'm not sure of the word order for intercalary months
		// Should "šün" go before the month designation or between the month designation and "month"
		month_phags1 = MongolianPhagspaIntercalaryMonth + " " + MongolianPhagspaMonths[LM] + " " + MongolianPhagspaMonthGenitive;
		month_phags2 = MongolianPhagspaIntercalaryMonthX + " " + MongolianPhagspaMonthsX[LM] + " " + MongolianPhagspaMonthGenitiveX;
		month_chi = ChineseIntercalaryMonth + ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishIntercalaryMonth + " " + EnglishMonths[LM] + " " + EnglishMonths[0];
	}
	else
	{
		month_phags1 = MongolianPhagspaMonths[LM] + " " + MongolianPhagspaMonthGenitive;
		month_phags2 = MongolianPhagspaMonthsX[LM] + " " + MongolianPhagspaMonthGenitiveX;
		month_chi = ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishMonths[LM] + " " + EnglishMonths[0];
	}

	// "day" is omitted in Mongolian Phags-pa texts
	var day_phags1 = MongolianPhagspaDays[LD];
	var day_phags2 = MongolianPhagspaDaysX[LD];
	var day_chi = ChineseDays[LD];
	var day_eng = EnglishDays[LD] + " " + EnglishDays[0];

	var CM = GetMonthCycle( GY, GM, GD );
	var CD = GetDayCycle( GY, GM, GD );
	var CH = GetHourCycle( CD, GH );

	var date_chi = year_chi + ChineseCyclicalTerm( CM ) + ChineseMonths[0] + ChineseCyclicalTerm( CD ) + ChineseDays[0] + ChineseCyclicalTerm( CH ) + ChineseHour;
	var date_eng = EnglishZodiacalTerm( LY ) + " " + EnglishYear + " " + EnglishZodiacalTerm( CM ) + " " + EnglishMonths[0] + " " + EnglishZodiacalTerm( CD ) + " " + EnglishDays[0] + " " + EnglishZodiacalTerm( CH ) + " " + EnglishHour;

	var monthcycle_phags1 = MongolianPhagspaCyclicalTerm( CM ) + " " + MongolianPhagspaMonths[0];
	var monthcycle_phags2 = MongolianPhagspaCyclicalTermX( CM ) + " " + MongolianPhagspaMonthsX[0];

	var daycycle_phags1 = MongolianPhagspaCyclicalTerm( CD ) + " " + MongolianPhagspaDays[0];
	var daycycle_phags2 = MongolianPhagspaCyclicalTermX( CD ) + " " + MongolianPhagspaDaysX[0];

	var hourcycle_phags1 = MongolianPhagspaCyclicalTerm( CH ) + " " + MongolianPhagspaHour;
	var hourcycle_phags2 = MongolianPhagspaCyclicalTermX( CH ) + " " + MongolianPhagspaHourX;

	var yearanimal = ( LY % 12 );
	var monthanimal = ( CM % 12 );
	var dayanimal = ( CD % 12 );
	var houranimal = HourIndex[GH];

	if ( houranimal == 12 )
	{
		houranimal = 0;
	}

	SetEnglishDate( "MiddleMongolian", GY, GM, GD, GH );

	document.getElementById( "phags_date" ).innerHTML = "<span class='phags tblr big' title='" + year_phags2 + " " + month_phags2 + " " + day_phags2 + "'>" + year_phags1 + " " + month_phags1 + " " + day_phags1 + "</span>";
	document.getElementById( "chinese_date" ).innerHTML = "<span title='" + year_eng + " " + month_eng + " " + day_eng + "'>" + year_chi + month_chi + day_chi + "</span> 【<span title='" + date_eng + "'>" + date_chi + "</span>】";

	document.getElementById( "phags_year" ).innerHTML = "<span class='phags tblr big' title='" + year_phags2 + "'>" + year_phags1 + "</span>";
	document.getElementById( "phags_month" ).innerHTML = "<span class='phags tblr big' title='" + monthcycle_phags2 + "'>" + monthcycle_phags1 + "</span>";
	document.getElementById( "phags_day" ).innerHTML = "<span class='phags tblr big' title='" + daycycle_phags2 + "'>" + daycycle_phags1 + "</span>";
	document.getElementById( "phags_hour" ).innerHTML = "<span class='phags tblr big' title='" + hourcycle_phags2 + "'>" + hourcycle_phags1 + "</span>";

	document.getElementById( "year_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[yearanimal], "jpg", "Year of the " + EnglishAnimals[yearanimal] );
	document.getElementById( "month_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[monthanimal], "jpg", "Month of the " + EnglishAnimals[monthanimal] );
	document.getElementById( "day_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[dayanimal], "jpg", "Day of the " + EnglishAnimals[dayanimal] );
	document.getElementById( "hour_picture" ).innerHTML = GetImage( ImagePath, AnimalImages1[houranimal], "jpg", "Hour of the " + EnglishAnimals[houranimal] );
}

// Called to set Middle Mongolian (Phags-pa) data for today's date
function LoadMiddleMongolianData()
{
	var date = GetInitialDate();
	SetMiddleMongolianDate( date["year"], date["month"], date["day"], date["hour"] );
	FillDateForm( date["year"], date["month"], date["day"], date["hour"] );
}

// Called to set Middle Mongolian (Phags-pa) data for a particular date specified on the page
function LoadMiddleMongolianDataForDate( offset )
{
	var date = GetDateToUse( offset );

	if ( date[0] != 0 )
	{
		SetMiddleMongolianDate( date[0], date[1], date[2], date[3] );

		if ( offset != 0 )
		{
			FillDateForm( date[0], date[1], date[2], date[3] );
		}
	}
}

// Sets the Jurchen data for the specified Gregorian date
// GY (Gregorian Year) = 1901..2100
// GM (Gregorian Month) = 1..12 for January..December
// GD (Gregorian Day) = 1..31
// GH (Gregorian Hour) = 0..23
function SetJurchenDate( GY, GM, GD, GH )
{
	var lunar_date = GetLunarDate( GY, GM, GD );
	var LY = lunar_date[0];
	var LM = lunar_date[1];
	var LD = lunar_date[2];

	var year_jur = JurchenCyclicalTerm( LY, JurchenYear, JurchenYearX );
	var year_chi = ChineseCyclicalTerm( LY ) + ChineseYear;
	var year_eng = EnglishCyclicalTerm( LY ) + " " + EnglishYear;

	var month_jur = "";
	var month_chi = "";
	var month_eng = "";

	if ( lunar_date[3] == 1 )
	{
		month_jur = JurchenMonth( LM, true );
		month_chi = ChineseIntercalaryMonth + ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishIntercalaryMonth + " " + EnglishMonths[LM] + " " + EnglishMonths[0];
	}
	else
	{
		month_jur = JurchenMonth( LM, false );
		month_chi = ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishMonths[LM] + " " + EnglishMonths[0];
	}

	var day_jur = "";
	if ( LD <= 10 )
	{
		day_jur = JurchenDayMing( LD );
	}
	else
	{
		day_jur = JurchenDayJin( LD );
	}
	var day_chi = ChineseDays[LD];
	var day_eng = EnglishDays[LD] + " " + EnglishDays[0];

	var CM = GetMonthCycle( GY, GM, GD );
	var CD = GetDayCycle( GY, GM, GD );
	var CH = GetHourCycle( CD, GH );

	var date_chi = year_chi + ChineseCyclicalTerm( CM ) + ChineseMonths[0] + ChineseCyclicalTerm( CD ) + ChineseDays[0] + ChineseCyclicalTerm( CH ) + ChineseHour;
	var date_eng = EnglishZodiacalTerm( LY ) + " " + EnglishYear + " " + EnglishZodiacalTerm( CM ) + " " + EnglishMonths[0] + " " + EnglishZodiacalTerm( CD ) + " " + EnglishDays[0] + " " + EnglishZodiacalTerm( CH ) + " " + EnglishHour;

	var monthcycle_jur = JurchenCyclicalTerm( CM, JurchenMonths[0], JurchenMonthsX[0] );
	var daycycle_jur = JurchenCyclicalTerm( CD, JurchenDaysJin[0], JurchenDaysJinX[0] );
	var hourcycle_jur = JurchenCyclicalTerm( CH, JurchenHour, JurchenHourX );

	var yearanimal = ( LY % 12 );
	var monthanimal = ( CM % 12 );
	var dayanimal = ( CD % 12 );
	var houranimal = HourIndex[GH];

	if ( houranimal == 12 )
	{
		houranimal = 0;
	}

	SetEnglishDate( "Jurchen", GY, GM, GD, GH );

	document.getElementById( "jurchen_date" ).innerHTML = year_jur + month_jur + day_jur;
	document.getElementById( "chinese_date" ).innerHTML = "<span title='" + year_eng + " " + month_eng + " " + day_eng + "'>" + year_chi + month_chi + day_chi + "</span> 【<span title='" + date_eng + "'>" + date_chi + "</span>】";

	document.getElementById( "jurchen_year" ).innerHTML = year_jur;
	document.getElementById( "jurchen_month" ).innerHTML = monthcycle_jur;
	document.getElementById( "jurchen_day" ).innerHTML = daycycle_jur;
	document.getElementById( "jurchen_hour" ).innerHTML = hourcycle_jur;
}

// Called to set Jurchen data for today's date
function LoadJurchenData()
{
	var date = GetInitialDate();
	SetJurchenDate( date["year"], date["month"], date["day"], date["hour"] );
	FillDateForm( date["year"], date["month"], date["day"], date["hour"] );
}

// Called to set Jurchen data for a particular date specified on the page
function LoadJurchenDataForDate( offset )
{
	var date = GetDateToUse( offset );

	if ( date[0] != 0 )
	{
		SetJurchenDate( date[0], date[1], date[2], date[3] );

		if ( offset != 0 )
		{
			FillDateForm( date[0], date[1], date[2], date[3] );
		}
	}
}

// Sets the KhitanLarge data for the specified Gregorian date
// GY (Gregorian Year) = 1901..2100
// GM (Gregorian Month) = 1..12 for January..December
// GD (Gregorian Day) = 1..31
// GH (Gregorian Hour) = 0..23
function SetKhitanLargeDate( GY, GM, GD, GH )
{
	var lunar_date = GetLunarDate( GY, GM, GD );
	var LY = lunar_date[0];
	var LM = lunar_date[1];
	var LD = lunar_date[2];

	var year_kls = KhitanLargeCyclicalTerm( LY, KhitanLargeYear, EnglishYear );
	var year_chi = ChineseCyclicalTerm( LY ) + ChineseYear;
	var year_eng = EnglishCyclicalTerm( LY ) + " " + EnglishYear;

	var month_kls = "";
	var month_chi = "";
	var month_eng = "";

	if ( lunar_date[3] == 1 )
	{
		month_kls = KhitanLargeMonth( LM, true );
		month_chi = ChineseIntercalaryMonth + ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishIntercalaryMonth + " " + EnglishMonths[LM] + " " + EnglishMonths[0];
	}
	else
	{
		month_kls = KhitanLargeMonth( LM, false );
		month_chi = ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishMonths[LM] + " " + EnglishMonths[0];
	}

	var day_kls = KhitanLargeDay( LD );
	var day_chi = ChineseDays[LD];
	var day_eng = EnglishDays[LD] + " " + EnglishDays[0];

	var CM = GetMonthCycle( GY, GM, GD );
	var CD = GetDayCycle( GY, GM, GD );
	var CH = GetHourCycle( CD, GH );

	var date_chi = year_chi + ChineseCyclicalTerm( CM ) + ChineseMonths[0] + ChineseCyclicalTerm( CD ) + ChineseDays[0] + ChineseCyclicalTerm( CH ) + ChineseHour;
	var date_eng = EnglishZodiacalTerm( LY ) + " " + EnglishYear + " " + EnglishZodiacalTerm( CM ) + " " + EnglishMonths[0] + " " + EnglishZodiacalTerm( CD ) + " " + EnglishDays[0] + " " + EnglishZodiacalTerm( CH ) + " " + EnglishHour;

	var monthcycle_kls = KhitanLargeCyclicalTerm( CM, KhitanLargeMonths[0], EnglishMonths[0] );
	var daycycle_kls = KhitanLargeCyclicalTerm( CD, KhitanLargeDays[0], EnglishDays[0] );
	var hourcycle_kls = KhitanLargeCyclicalTerm( CH, KhitanLargeHour, EnglishHour );

	var yearanimal = ( LY % 12 );
	var monthanimal = ( CM % 12 );
	var dayanimal = ( CD % 12 );
	var houranimal = HourIndex[GH];

	if ( houranimal == 12 )
	{
		houranimal = 0;
	}

	SetEnglishDate( "KhitanLarge", GY, GM, GD, GH );

	document.getElementById( "khitan_date" ).innerHTML = year_kls + month_kls + day_kls;
	document.getElementById( "chinese_date" ).innerHTML = "<span title='" + year_eng + " " + month_eng + " " + day_eng + "'>" + year_chi + month_chi + day_chi + "</span> 【<span title='" + date_eng + "'>" + date_chi + "</span>】";

	document.getElementById( "khitan_year" ).innerHTML = year_kls;
	document.getElementById( "khitan_month" ).innerHTML = monthcycle_kls;
	document.getElementById( "khitan_day" ).innerHTML = daycycle_kls;
	document.getElementById( "khitan_hour" ).innerHTML = hourcycle_kls;
}

// Called to set KhitanLarge data for today's date
function LoadKhitanLargeData()
{
	var date = GetInitialDate();
	SetKhitanLargeDate( date["year"], date["month"], date["day"], date["hour"] );
	FillDateForm( date["year"], date["month"], date["day"], date["hour"] );
}

// Called to set KhitanLarge data for a particular date specified on the page
function LoadKhitanLargeDataForDate( offset )
{
	var date = GetDateToUse( offset );

	if ( date[0] != 0 )
	{
		SetKhitanLargeDate( date[0], date[1], date[2], date[3] );

		if ( offset != 0 )
		{
			FillDateForm( date[0], date[1], date[2], date[3] );
		}
	}
}

// Sets the KhitanSmall data for the specified Gregorian date
// GY (Gregorian Year) = 1901..2100
// GM (Gregorian Month) = 1..12 for January..December
// GD (Gregorian Day) = 1..31
// GH (Gregorian Hour) = 0..23
function SetKhitanSmallDate( GY, GM, GD, GH )
{
	var lunar_date = GetLunarDate( GY, GM, GD );
	var LY = lunar_date[0];
	var LM = lunar_date[1];
	var LD = lunar_date[2];

	var year_kss = KhitanSmallCyclicalTerm( LY, KhitanSmallYear, KhitanSmallYearX );
	var year_chi = ChineseCyclicalTerm( LY ) + ChineseYear;
	var year_eng = EnglishCyclicalTerm( LY ) + " " + EnglishYear;

	var month_kss = "";
	var month_chi = "";
	var month_eng = "";

	if ( lunar_date[3] == 1 )
	{
		month_kss = KhitanSmallMonth( LM, true );
		month_chi = ChineseIntercalaryMonth + ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishIntercalaryMonth + " " + EnglishMonths[LM] + " " + EnglishMonths[0];
	}
	else
	{
		month_kss = KhitanSmallMonth( LM, false );
		month_chi = ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishMonths[LM] + " " + EnglishMonths[0];
	}

	var day_kss = KhitanSmallDay( LD );
	var day_chi = ChineseDays[LD];
	var day_eng = EnglishDays[LD] + " " + EnglishDays[0];

	var CM = GetMonthCycle( GY, GM, GD );
	var CD = GetDayCycle( GY, GM, GD );
	var CH = GetHourCycle( CD, GH );

	var date_chi = year_chi + ChineseCyclicalTerm( CM ) + ChineseMonths[0] + ChineseCyclicalTerm( CD ) + ChineseDays[0] + ChineseCyclicalTerm( CH ) + ChineseHour;
	var date_eng = EnglishZodiacalTerm( LY ) + " " + EnglishYear + " " + EnglishZodiacalTerm( CM ) + " " + EnglishMonths[0] + " " + EnglishZodiacalTerm( CD ) + " " + EnglishDays[0] + " " + EnglishZodiacalTerm( CH ) + " " + EnglishHour;

	var monthcycle_kss = KhitanSmallCyclicalTerm( CM, KhitanSmallMonths[0], KhitanSmallMonthsX[0] );
	var daycycle_kss = KhitanSmallCyclicalTerm( CD, KhitanSmallDays[0], KhitanSmallDaysX[0] );
	var hourcycle_kss = KhitanSmallCyclicalTerm( CH, KhitanSmallHour, KhitanSmallHourX );

	var yearanimal = ( LY % 12 );
	var monthanimal = ( CM % 12 );
	var dayanimal = ( CD % 12 );
	var houranimal = HourIndex[GH];

	if ( houranimal == 12 )
	{
		houranimal = 0;
	}

	SetEnglishDate( "KhitanSmall", GY, GM, GD, GH );

	document.getElementById( "khitan_date" ).innerHTML = "<p class='kss_rotated vert vbig top'>" + year_kss + month_kss + day_kss + "</p>";
	document.getElementById( "chinese_date" ).innerHTML = "<span title='" + year_eng + " " + month_eng + " " + day_eng + "'>" + year_chi + month_chi + day_chi + "</span> 【<span title='" + date_eng + "'>" + date_chi + "</span>】";

	document.getElementById( "khitan_year" ).innerHTML = "<p class='kss_rotated vert vbig'>" + year_kss + "</p>";
	document.getElementById( "khitan_month" ).innerHTML = "<p class='kss_rotated vert vbig'>" + monthcycle_kss + "</p>";
	document.getElementById( "khitan_day" ).innerHTML = "<p class='kss_rotated vert vbig'>" + daycycle_kss + "</p>";
	document.getElementById( "khitan_hour" ).innerHTML = "<p class='kss_rotated vert vbig'>" + hourcycle_kss + "</p>";
}

// Called to set KhitanSmall data for today's date
function LoadKhitanSmallData()
{
	var date = GetInitialDate();
	SetKhitanSmallDate( date["year"], date["month"], date["day"], date["hour"] );
	FillDateForm( date["year"], date["month"], date["day"], date["hour"] );
}

// Called to set KhitanSmall data for a particular date specified on the page
function LoadKhitanSmallDataForDate( offset )
{
	var date = GetDateToUse( offset );

	if ( date[0] != 0 )
	{
		SetKhitanSmallDate( date[0], date[1], date[2], date[3] );

		if ( offset != 0 )
		{
			FillDateForm( date[0], date[1], date[2], date[3] );
		}
	}
}

// Sets the Tangut data for the specified Gregorian date
// GY (Gregorian Year) = 1901..2100
// GM (Gregorian Month) = 1..12 for January..December
// GD (Gregorian Day) = 1..31
// GH (Gregorian Hour) = 0..23
function SetTangutDate( GY, GM, GD, GH )
{
	var lunar_date = GetLunarDate( GY, GM, GD );
	var LY = lunar_date[0];
	var LM = lunar_date[1];
	var LD = lunar_date[2];

	var year_tang = TangutCyclicalTerm( LY, TangutYear, TangutYearMiyake );
	var year_chi = ChineseCyclicalTerm( LY ) + ChineseYear;
	var year_eng = EnglishCyclicalTerm( LY ) + " " + EnglishYear;

	var month_tang = "";
	var month_chi = "";
	var month_eng = "";

	if ( lunar_date[3] == 1 )
	{
		month_tang = TangutMonth( LM, true );
		month_chi = ChineseIntercalaryMonth + ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishIntercalaryMonth + " " + EnglishMonths[LM] + " " + EnglishMonths[0];
	}
	else
	{
		month_tang = TangutMonth( LM, false );
		month_chi = ChineseMonths[LM] + ChineseMonths[0];
		month_eng = EnglishMonths[LM] + " " + EnglishMonths[0];
	}

	var day_tang = TangutDay( LD );
	var day_chi = ChineseDays[LD];
	var day_eng = EnglishDays[LD] + " " + EnglishDays[0];

	var CM = GetMonthCycle( GY, GM, GD );
	var CD = GetDayCycle( GY, GM, GD );
	var CH = GetHourCycle( CD, GH );

	var date_chi = year_chi + ChineseCyclicalTerm( CM ) + ChineseMonths[0] + ChineseCyclicalTerm( CD ) + ChineseDays[0] + ChineseCyclicalTerm( CH ) + ChineseHour;
	var date_eng = EnglishZodiacalTerm( LY ) + " " + EnglishYear + " " + EnglishZodiacalTerm( CM ) + " " + EnglishMonths[0] + " " + EnglishZodiacalTerm( CD ) + " " + EnglishDays[0] + " " + EnglishZodiacalTerm( CH ) + " " + EnglishHour;

	var monthcycle_tang = TangutCyclicalTerm( CM, TangutMonths[0], TangutMonthsMiyake[0] );
	var daycycle_tang = TangutCyclicalTerm( CD, TangutDays[0], TangutDaysMiyake[0] );
	var hourcycle_tang = TangutCyclicalTerm( CH, TangutHour, TangutHourMiyake );

	var yearanimal = ( LY % 12 );
	var monthanimal = ( CM % 12 );
	var dayanimal = ( CD % 12 );
	var houranimal = HourIndex[GH];

	if ( houranimal == 12 )
	{
		houranimal = 0;
	}

	SetEnglishDate( "Tangut", GY, GM, GD, GH );

	document.getElementById( "tangut_date" ).innerHTML = year_tang + month_tang + day_tang;
	document.getElementById( "chinese_date" ).innerHTML = "<span title='" + year_eng + " " + month_eng + " " + day_eng + "'>" + year_chi + month_chi + day_chi + "</span> 【<span title='" + date_eng + "'>" + date_chi + "</span>】";

	document.getElementById( "tangut_year" ).innerHTML = year_tang;
	document.getElementById( "tangut_month" ).innerHTML = monthcycle_tang;
	document.getElementById( "tangut_day" ).innerHTML = daycycle_tang;
	document.getElementById( "tangut_hour" ).innerHTML = hourcycle_tang;
}

// Called to set Tangut data for today's date
function LoadTangutData()
{
	if ( location.search )
	{
		var params = location.search.substring(1).split( "&" );
		
		for ( var i = 0; i < params.length; i++ )
		{
			var a = params[i].split( "=" );
			var param = a[0].toLowerCase();
			var value = unescape( a[1] );

			if ( param == "font" )
			{
				document.getElementById( "tangut_date" ).style.fontFamily = value;
				document.getElementById( "tangut_year" ).style.fontFamily = value;
				document.getElementById( "tangut_month" ).style.fontFamily = value;
				document.getElementById( "tangut_day" ).style.fontFamily = value;
				document.getElementById( "tangut_hour" ).style.fontFamily = value;
			}

			if ( param == "size" )
			{
				document.getElementById( "tangut_date" ).style.fontSize = value;
				document.getElementById( "tangut_year" ).style.fontSize = value;
				document.getElementById( "tangut_month" ).style.fontSize = value;
				document.getElementById( "tangut_day" ).style.fontSize = value;
				document.getElementById( "tangut_hour" ).style.fontSize = value;
			}
		}
	}

	var date = GetInitialDate();
	SetTangutDate( date["year"], date["month"], date["day"], date["hour"] );
	FillDateForm( date["year"], date["month"], date["day"], date["hour"] );
}

// Called to set Tangut data for a particular date specified on the page
function LoadTangutDataForDate( offset )
{
	var date = GetDateToUse( offset );

	if ( date[0] != 0 )
	{
		SetTangutDate( date[0], date[1], date[2], date[3] );

		if ( offset != 0 )
		{
			FillDateForm( date[0], date[1], date[2], date[3] );
		}
	}
}

// Get the initial date:
// Either the current date and time
// Or the date and time passed to the page in following format (all parameters optional)
// https://www.babelstone.co.uk/Calendar/Manchu.html?year=1985&month=2&day=19&hour=23
// 
function GetInitialDate()
{
	var date = {};

	// Default to the current date and time
	var now = new Date();
	date["year"] = now.getFullYear();
	date["month"] = now.getMonth() + 1;
	date["day"] = now.getDate();
	date["hour"] = now.getHours();

	// Override any date and time elements passed to the page as parameters
	if ( location.search )
	{
		var params = location.search.substring(1).split( "&" );

		for ( var i = 0; i < params.length; i++ )
		{
			var pair = params[i].split( "=" );
			var name = pair[0].toLowerCase();
			var value = parseInt( pair[1] );

			if ( name == "year" )
			{
				if ( ( value >= FirstYear ) && ( value <= LastYear ) )
				{
					date["year"] = value;
				}
			}
			else if ( name == "month" )
			{
				if ( ( value >= 1 ) && ( value <= 12 ) )
				{
					date["month"] = value;
				}
			}
			else if ( name == "day" )
			{
				if ( ( value >= 1 ) && ( value <= 31 ) )
				{
					var maxDay = DaysForMonth( date["year"], date["month"] );
					if ( value > maxDay )
					{
						value = maxDay;
					}
					date["day"] = value;
				}
			}
			else if ( name == "hour" )
			{
				if ( ( value >= 1 ) && ( value <= 23 ) )
				{
					date["hour"] = value;
				}
			}
		}
	}

	return date;
}

function SetEnglishDate( page, GY, GM, GD, GH )
{
	var weekday = DayOfWeek( GY, GM, GD );
	var datelink = "https://www.babelstone.co.uk/Calendar/" + page + ".html?year=" + GY + "&month=" + GM + "&day=" + GD + "&hour=" + GH;
	document.getElementById( "english_date" ).innerHTML = EnglishDayOfWeek[weekday] + " <a href=\"" + datelink + "\" title=\"Link to this date\">" + EnglishDays[GD] + " " + EnglishSolarMonths[GM] + " " + GY + "</a>";
}
