--https://create.roblox.com/store/asset/117995749238476/DataStorability-BETA

--[[------------------Nut Projects-------------------
---------------------DataStorability-----------------

Ever wanted to store DataTypes like Vector3s and Instances in datastores?
But uh oh! You cant serialize them!
Thats why i created this module to prevent this and make it so that you can store anything!

--"I can do anything!" - Jevil from hit game DELTARUNE
-----------------------------------------------------

This uses HttpService, so make sure you have api services enabled!
(like if you hadn't turned them on to store data in the first place...)

-----------------------------------------------------]]



local storableData = {}
local ReflectionService = game:GetService("ReflectionService")
local HttpService = game:GetService("HttpService")


function startsWith(str:string, start:string)
	return str:sub(1,start:len()) == start
end


function storableData.Encode(data)
	if typeof(data) == "Vector3" then
		local x = tostring(data.X)
		local y = tostring(data.Y)
		local z = tostring(data.Z)
		return `Vector3 {x},{y},{z}`
	end
	if typeof(data) == "Instance" then
		local t = {
			Name = data.Name,
			ClassName = data.ClassName
		}
		for _,v in pairs(ReflectionService:GetPropertiesOfClass(data.ClassName, SecurityCapabilities.fromCurrent())) do
			if not t[v.Name] and typeof(data[v.Name]) ~= "Instance" then
				t[v.Name] = data[v.Name]
			end
		end
		local success, encoded = pcall(function()
			return HttpService:JSONEncode(t)
		end)
		if not success then
			warn("Could not encode JSON of instance "..data.Name..":", encoded)
			return
		end
		return `Instance {encoded}`
	end
	if typeof(data) == "table" then
		local success, json = pcall(function()
			return HttpService:JSONEncode(data)
		end)
		if success then
			return "Table "..json
		else
			warn("Unable to encode table:", json)
		end
	end
	return data
end

function storableData.Decode(encoded)
	if startsWith(encoded, "Vector3") then
		local values = encoded:gsub("Vector3 ", ""):split(",")
		local x,y,z = tonumber(values[1]),tonumber(values[2]),tonumber(values[3])
		return Vector3.new(x, y, z)
	end
	if startsWith(encoded, "Instance") then
		local encodedjson = encoded:gsub("Instance ", "")
		local success, decoded = pcall(function()
			return HttpService:JSONDecode(encodedjson)
		end)
		if not success then
			warn("Could not decode data.")
			return
		end
		local obj = Instance.new(decoded.ClassName)
		for k,v in pairs(decoded) do
			if obj[k] ~= v then
				obj[k] = v
			end
		end
		return obj
	end
	if startsWith(encoded, "Table") then
		local encodedjson = encoded:gsub("Table ", "")
		local success, decoded = pcall(function()
			return HttpService:JSONDecode(encodedjson)
		end)
		if success then
			return decoded
		else
			warn("Could not decode json:", decoded)
		end
	end
	return encoded
end
return storableData
